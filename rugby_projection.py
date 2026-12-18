"""
The Rugby projection - an azimuthal hyperbolic-logarithmic projection centered near -73.90,40.88 : a QGIS Processing tool.

Redraws any vector layer as a "smell map": true bearings from a home point (-73.90,40.88 here),
with near things huge and far things squeezed against the rim.

INSTALL  Processing Toolbox > Python icon > Add Script to Toolbox > this file.
         It appears under Scripts > Rugby > Rugby projection.

THE MATH
    d = geodesic distance from home, in miles
    b = compass bearing from home
    D = 12,451 miles (half way round the world, so the rim is the antipode)

    r(d) = R * [ W * (d / (d + H)) * ((D + H) / D)  +  (1 - W) * ln(1 + d) / ln(1 + D) ]

    x = r * sin(b)      y = r * cos(b)

    W  near weight    0.6 on the Rugby map. 0 is a plain logarithmic map.
    H  half distance  1.2 miles on the Rugby map. Bigger spreads the near zone wider.
    R  rim radius     10,000 map units. Only sets the size of the drawing.

Output coordinates are drawing units on a made-up plane, not real-world positions.
"""
import math

from qgis.core import (
    QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsCsException,
    QgsFeature, QgsFeatureSink, QgsGeometry, QgsPointXY, QgsProcessing,
    QgsProcessingAlgorithm, QgsProcessingException, QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource, QgsProcessingParameterNumber,
    QgsProcessingParameterPoint, QgsWkbTypes,
)

MILE = 1609.344
D_MAX = 12451.0

# A flat, made-up drawing plane, so no GIS mistakes the output for degrees.
PLANE = ('ENGCRS["Smell map",EDATUM["Home"],CS[Cartesian,2],'
         'AXIS["x",east,ORDER[1]],AXIS["y",north,ORDER[2]],LENGTHUNIT["metre",1]]')


def radius(miles, w, h, rim):
    near = miles / (miles + h) * (D_MAX + h) / D_MAX
    far = math.log1p(miles) / math.log1p(D_MAX)
    return rim * (w * near + (1 - w) * far)


class RugbyProjection(QgsProcessingAlgorithm):
    def name(self):
        return "rugby_projection"

    def displayName(self):
        return "Rugby projection"

    def group(self):
        return "Rugby"

    def groupId(self):
        return "rugby"

    def createInstance(self):
        return RugbyProjection()

    def shortHelpString(self):
        return (
            "Redraws a layer with true bearings from a home point and distances "
            "squeezed so that near is huge and far is tiny.\n\n"
            "Run every layer through it with the SAME home and settings so they line up. "
            "Set the project CRS to 'No CRS'.\n\n"
            "Use land polygons, not ocean polygons: the far side of the world tears "
            "any polygon that contains it. Draw the sea as a circle of the rim radius."
        )

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "INPUT", "Layer to warp", [QgsProcessing.TypeVectorAnyGeometry]))
        self.addParameter(QgsProcessingParameterPoint(
            "HOME", "Home (longitude, latitude)", "-73.90,40.88 [EPSG:4326]"))
        dbl = QgsProcessingParameterNumber.Double
        self.addParameter(QgsProcessingParameterNumber(
            "WEIGHT", "Near weight (0 = plain logarithmic map)", dbl, 0.6, minValue=0, maxValue=1))
        self.addParameter(QgsProcessingParameterNumber(
            "HALF", "Half distance, in miles", dbl, 1.2, minValue=0.01))
        self.addParameter(QgsProcessingParameterNumber(
            "RIM", "Rim radius, in map units", dbl, 10000, minValue=1))
        self.addParameter(QgsProcessingParameterFeatureSink("OUTPUT", "Warped"))

    # -- geometry helpers ---------------------------------------------------
    def _bend(self, p):
        d = math.hypot(p[0], p[1])
        if d == 0:
            return QgsPointXY(0, 0)
        k = radius(d / MILE, self.w, self.h, self.rim) / d
        return QgsPointXY(p[0] * k, p[1] * k)

    @staticmethod
    def _densify(pts):
        """Add vertices: fine near home, coarse far away."""
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dy)
            if length == 0:
                continue
            t = max(0.0, min(1.0, -(a[0] * dx + a[1] * dy) / length ** 2))
            closest = math.hypot(a[0] + t * dx, a[1] + t * dy)
            n = min(2000, max(1, math.ceil(length / max(25.0, 0.04 * closest))))
            out += [(a[0] + dx * i / n, a[1] + dy * i / n) for i in range(1, n + 1)]
        return out

    def _line(self, pts):
        return [self._bend(p) for p in self._densify([(p.x(), p.y()) for p in pts])]

    def _part(self, g):
        if g.type() == QgsWkbTypes.PointGeometry:
            p = g.asPoint()
            return QgsGeometry.fromPointXY(self._bend((p.x(), p.y())))
        if g.type() == QgsWkbTypes.LineGeometry:
            return QgsGeometry.fromPolylineXY(self._line(g.asPolyline()))
        poly = QgsGeometry.fromPolygonXY([self._line(r) for r in g.asPolygon() if len(r) > 3])
        return poly if poly.isGeosValid() else poly.makeValid()

    # -- run ----------------------------------------------------------------
    def processAlgorithm(self, parameters, context, feedback):
        src = self.parameterAsSource(parameters, "INPUT", context)
        if src is None:
            raise QgsProcessingException("Could not read the input layer.")
        wgs = QgsCoordinateReferenceSystem("EPSG:4326")
        home = self.parameterAsPoint(parameters, "HOME", context, wgs)
        self.w = self.parameterAsDouble(parameters, "WEIGHT", context)
        self.h = self.parameterAsDouble(parameters, "HALF", context)
        self.rim = self.parameterAsDouble(parameters, "RIM", context)

        aeqd = QgsCoordinateReferenceSystem.fromProj(
            f"+proj=aeqd +lat_0={home.y()} +lon_0={home.x()} +datum=WGS84 +units=m +no_defs")
        to_wgs = QgsCoordinateTransform(src.sourceCrs(), wgs, context.transformContext())
        to_aeqd = QgsCoordinateTransform(wgs, aeqd, context.transformContext())

        sink, dest = self.parameterAsSink(
            parameters, "OUTPUT", context, src.fields(),
            QgsWkbTypes.multiType(QgsWkbTypes.flatType(src.wkbType())),
            QgsCoordinateReferenceSystem.fromWkt(PLANE))
        if sink is None:
            raise QgsProcessingException("Could not create the output layer.")

        total = src.featureCount() or 1
        skipped = 0
        for i, f in enumerate(src.getFeatures()):
            if feedback.isCanceled():
                break
            out = QgsFeature(f)
            g = QgsGeometry(f.geometry())
            if not g.isNull() and not g.isEmpty():
                try:
                    g.transform(to_wgs)
                    if g.type() != QgsWkbTypes.PointGeometry:
                        g = QgsGeometry(g.constGet().segmentize())
                        g = g.densifyByDistance(0.25)
                    g.transform(to_aeqd)
                    parts = [self._part(p) for p in g.asGeometryCollection()]
                    parts = [p for p in parts if not p.isNull() and not p.isEmpty()]
                    polygons = g.type() == QgsWkbTypes.PolygonGeometry
                    g = (QgsGeometry.unaryUnion(parts) if polygons
                         else QgsGeometry.collectGeometry(parts))
                    if polygons:
                        g.convertGeometryCollectionToSubclass(QgsWkbTypes.PolygonGeometry)
                    if g.isEmpty():
                        skipped += 1
                        continue
                    g.convertToMultiType()
                    out.setGeometry(g)
                except QgsCsException:
                    skipped += 1
                    continue
            sink.addFeature(out, QgsFeatureSink.FastInsert)
            feedback.setProgress(100 * (i + 1) / total)
        if skipped:
            feedback.pushWarning(f"{skipped} features could not be projected and were skipped.")
        return {"OUTPUT": dest}
