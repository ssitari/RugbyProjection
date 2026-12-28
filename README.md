# The Rugby Projection

The **Rugby projection** (an instantiation of the *azimuthal hyperbolic–logarithmic projection*) is a whole-world map centered on the home of Rugby the dog (in this configuration, centered on Rugby’s bed, near -73.90,40.88). The projection is an attempt to visually represent the world according to Rugby and his own perception of smell space. For a human it will appear to squeeze distance so his neighborhood fills most of the map and further distances are pressed against the rim. As presented, everything within a mile of Rugby’s bed takes up 30% of the map's radius, and everything beyond 1,000 miles shares the outer 11%. It is named for Rugby, the world’s loveliest lagotto Romagnolo, currently living in the Bronx, for whom it was designed in December 2026. The Rugby projection is a “compromise” projection: it is neither conformal, equal-area nor equidistant. Like Rugby himself the projection seeks meaningful balance and compromise. Only directions from the heart are true.

While similar distance distorting approaches have been made, no published projection with this radial function is known to exist. Thus, the naming rights belong to Rugby.

---

## Read it online

[View on GitHub Pages](https://ssitari.github.io/RugbyProjection/)

---

![The world on the Rugby projection, centered on Rugby's home in the Bronx: nearby streets and parks fill the middle of the disk, the rest of New York City curves around them, and the other continents are squeezed into thin arcs at the rim](images/rugby-map.png)

Projection parameters, documentation and QGIS processing script may be found here:

- [The Rugby Projection](RugbyProjection.md): definition, parameters, distortion, inverse, prior art and citation
- [Rugby, the Center of the World](https://ssitari.github.io/RugbyProjection/example-map.html): an example map on the Rugby projection ([full-resolution SVG](RugbyMap.svg), 35 MB)
- [rugby_projection.py](rugby_projection.py): QGIS Processing script
- [RugbyMap/](https://github.com/ssitari/RugbyProjection/tree/main/RugbyMap): the warped layers behind the map above (GeoPackage, in smell-map plane coordinates) and the basemap image

## Acknowledgements

Map data for the layers in `RugbyMap/` and the map above:

- Streets: [NYC Street Centerline (CSCL)](https://data.cityofnewyork.us/City-Government/Centerline/inkn-q76z), NYC Office of Technology and Innovation, via NYC Open Data
- Parks: [NYC Planimetric Database: Open Space (Parks)](https://data.cityofnewyork.us/City-Government/NYC-Planimetric-Database-Open-Space-Parks-/g84h-jbjm), NYC Office of Technology and Innovation, via NYC Open Data
- Boroughs: [Borough Boundaries](https://data.cityofnewyork.us/City-Government/Borough-Boundaries/gthc-hcne) (water areas excluded), NYC Department of City Planning, via NYC Open Data
- Countries: [Admin 0 – Countries](https://www.naturalearthdata.com/downloads/), Natural Earth

Most of the code written with assistance from [Claude](https://claude.ai) (Anthropic).
