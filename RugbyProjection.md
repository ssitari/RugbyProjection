# The Rugby Projection

## Definition

The projection is azimuthal: each point keeps its true bearing θ from the center, and only its distance from the center is changed. Take d as the geodesic distance from the center to the point, in miles, and D = 12,451 miles, the distance to the antipode. The map radius is:

$$r(d) = R\left[\, W\,\frac{d}{d+H}\cdot\frac{D+H}{D} \,+\, (1-W)\,\frac{\ln(1+d)}{\ln(1+D)} \,\right]$$

The plane coordinates, with y pointing north at the center, are:

$$x = r(d)\,\sin\theta \qquad y = r(d)\,\cos\theta$$

The first term is a hyperbola that saturates: it spends half its share of the radius within H miles of the center. The second is a logarithm, so every tenfold step in distance gets about the same width of map. The factors (D+H)/D and ln(1+D) put the antipode exactly on the rim, at r = R. Using ln(1+d) rather than ln d keeps the center a point, so it is not a hole.

Compute d and θ on the ellipsoid with any geodesic solver, such as Karney's in GeographicLib or pyproj's Geod.inv. Equivalently, project with an azimuthal equidistant projection centered on the same point, then rescale each coordinate pair by r(ρ)/ρ, where ρ is its distance from the origin.

## Parameters

The standard Rugby projection uses W = 0.6 and H = 1.2 miles, centered on the subject's home.

| Parameter | Symbol | Standard value | Effect |
|----|----|----|----|
| Center | φ₀, λ₀ | Home, in degrees | The single point every bearing is true from |
| Near weight | W | 0.6 | Share of the radius given to the hyperbolic near zone; 0 gives a pure log-azimuthal map |
| Half distance | H | 1.2 mi | Raise it to spread the neighborhood wider; lower it to tighten on the center |
| Rim radius | R | any | Sets the size of the drawing only |
| Antipodal distance | D | 12,451 mi | Fixed for Earth; puts the antipode on the rim |

The parameters are in miles. To work in kilometres, convert H and D (D = 20,038 km) and use d in kilometres. Because ln(1+d) is not scale-free, the log term then changes slightly, so the map is not identical. When a map uses non-standard values, state them on the map, for example *Rugby projection, W = 0.4, H = 2 mi, centered at 40.88° N, 73.90° W*.

## Properties and distortion

The Rugby projection is a compromise projection: it is neither conformal, equal-area nor equidistant. Only directions from the center are true. The first 3.3 miles take half the radius, compared with about 100 miles on a pure log-azimuthal map.

![Line chart of the share of map radius reached at each distance from the center, on a log scale: the Rugby projection reaches half the radius at 3.3 miles, far ahead of a pure log-azimuthal map and the azimuthal equidistant projection](images/radius-share.png)

Computed from the formula with W = 0.6, H = 1.2 mi, D = 12,451 mi

At the center, scale is the same in every direction, so the immediate neighborhood is drawn close to its true shape at 0.54 R per mile. Farther out, distance along a radius is squeezed much harder than distance around a circle. Features flatten toward the center and stretch along the rings, which is why Long Island becomes a long arc on the Rugby map.

| Distance from center | Stretch along the ring vs. along the radius |
|----------------------|---------------------------------------------|
| 0 mi                 | 1.0× (true shape)                           |
| 1 mi                 | 1.8×                                        |
| 10 mi                | 6.6×                                        |
| 100 mi               | 16×                                         |
| 1,000 mi             | 21×                                         |
| 5,000 mi             | 30×                                         |

The antipode is stretched into the whole rim, as on the azimuthal equidistant projection.

## Inverse

The inverse has no closed form, but it is easy to compute because r(d) rises steadily from 0 at the center to R at the antipode. From a map point (x, y):

1.  Get the bearing θ = atan2(x, y) and the map radius r = √(x² + y²).

2.  Solve r(d) = r for d. Bisection on 0 ≤ d ≤ D converges in about 50 steps; Newton's method, using the derivative below and starting from d = H·r/R, converges in a handful.

3.  Go out d miles from the center on bearing θ with a direct geodesic solver to get latitude and longitude.

$$r'(d) = R\left[\, W\,\frac{H}{(d+H)^2}\cdot\frac{D+H}{D} \,+\, \frac{1-W}{(1+d)\,\ln(1+D)} \,\right]$$

The rim itself has no unique inverse, since every point on it is the antipode.

## Lineage and prior art

The Rugby projection belongs to a small family of azimuthal maps that redraw distance from a center to make a point about proximity. What it adds is a smooth, two-part radius that magnifies the immediate neighborhood, stays defined at the center, and still lands the antipode on the rim.

- **Hägerstrand's logarithmic map (1957).** Mapping migration around Asby, Sweden, Hägerstrand used the logarithm of distance as the map radius, enlarging the area near the center where most moves happen ([Tobler 2008](https://cartographicperspectives.org/index.php/journal/article/download/cp59-tobler/pdf/1461)). Its center is a hole, because ln 0 is minus infinity; the Rugby projection's ln(1+d) term closes it.

- **Snyder's magnifying-glass projections (1987).** Snyder put a standard azimuthal map inside a circle around the region of interest and reduced the radial scale to zero beyond it ([USGS record](https://pubs.usgs.gov/publication/70014498)). On a plot of map distance against true distance it is a kinked line. The Rugby projection has no inner disk and no kink: its radial scale falls smoothly from the center outward.

- **Tobler's unusual projections (2008).** Tobler treats azimuthal maps like graph paper and adds "myopic", cube-root and cost-distance variants, including a cube-root view centered on Santa Barbara ([Tobler 2008](https://cartographicperspectives.org/index.php/journal/article/download/cp59-tobler/pdf/1461)).

- **The Relational Reprojection Platform.** McGlynn and Payne's open-source R/Shiny tool reprojects points and basemaps around a center with linear, square-root, logarithmic or stepwise distance decay ([McGlynn & Payne](https://cartographicperspectives.org/index.php/journal/article/download/1869/2379/14875)).

No published projection with this radial function was found; the name is proposed here.

## Implementation

The reference implementation is a QGIS Processing script, [rugby_projection.py](rugby_projection.py), tested in QGIS 3.34. The projection is not in PROJ, ArcGIS Pro or QGIS's coordinate system list, and it cannot be written as a custom CRS, so layers are transformed into a flat drawing plane rather than reprojected on the fly.

1.  In QGIS, open the Processing Toolbox, click the Python icon, choose **Add Script to Toolbox** and pick the file. It appears as **Scripts › Rugby › Rugby projection**.

2.  Run it on each layer with the same center, W, H and R, or the layers will not line up.

3.  Set the project CRS to **No CRS**. The output carries a placeholder engineering CRS named "Smell map", so no program mistakes it for degrees.

4.  For cartography in ArcGIS Pro, add the warped layers to a map with an unknown coordinate system.

Practical notes:

- **Densify first.** The script adds vertices automatically (finely near the center, coarsely far away), because straight lines between input vertices bend under the projection.

- **Project land, not sea.** A polygon that contains the antipode tears, because the antipode becomes the whole rim. Draw the ocean as a circle of radius R.

- **Draw rings and bearings in the plane.** A distance ring of d miles is a circle of radius r(d); a bearing line is a straight ray from the center.

- **Small features near the rim.** Countries more than 5,000 miles away get under 4% of the radius, so simplify or drop them rather than draw slivers.

## Naming and citation

| Form | Use |
|----|----|
| Rugby projection | Everyday name, on maps and in conversation |
| Azimuthal hyperbolic–logarithmic projection | Formal descriptive name, in technical writing |
| Rugby (W = 0.6, H = 1.2 mi) | Short label for the standard parameters |

Following the convention that a map should state its projection's parameters ([Snyder 1987](https://pubs.usgs.gov/publication/70015156)), label a finished map with the name, the center and any non-standard W or H.

Suggested citation: Glass, Eric. 2026. *The Rugby Projection: An Azimuthal Hyperbolic–Logarithmic Map Projection.* Technical note, December 2026.

## Sources

- Snyder, J. P. 1987. "Magnifying-Glass" Azimuthal Map Projections. *American Cartographer* 14 (1): 61–68. [USGS record](https://pubs.usgs.gov/publication/70014498)

- Snyder, J. P. 1987. Labeling Projections on Published Maps. *American Cartographer* 14 (1): 21–27. [USGS record](https://pubs.usgs.gov/publication/70015156)

- Tobler, W. 2008. Unusual Map Projections. *Cartographic Perspectives* 59: 28–40. [PDF](https://cartographicperspectives.org/index.php/journal/article/download/cp59-tobler/pdf/1461)

- McGlynn, E., and W. B. Payne. Counter-GIS Experiments in Distance Interpolation with the Relational Reprojection Platform. *Cartographic Perspectives* 108. [PDF](https://cartographicperspectives.org/index.php/journal/article/download/1869/2379/14875)

- Hägerstrand, T. 1957. *Migration and Area.* Lund Studies in Geography, Ser. B, 13. Cited via Tobler 2008.
