# Relief and 3D map scripts

Python scripts that draw the raised-relief and 3D editions of the Map Gallery (December 2026).

| File | What it does |
| --- | --- |
| `getdem.py` | Reads the Copernicus GLO-30 DEM from its public AWS bucket and averages it to 240 m (`dem_240m.tif`) |
| `gallery.py` | Shared page design, projection and relief shading |
| `scene.py` | 3D engine: hexagons and extruded polygons, 40° tilted view, cast shadows |
| `g2.py` | G1-2 relief maps (run this first: `grel.py` reuses its shading) |
| `grel.py` | Relief maps for G1-3, G1-4, G1-5, G1-6 and G1-8 |
| `g3d.py` | All 3D maps, including Lake Chad (G1-1) |
| `g4.py` | Second batch (state maps, Lake Chad 2–4, the four cities, Port Harcourt at 10 m) |

**Inputs:** the Earth Engine exports of each set, placed in `data/` under the short names used in the scripts (for example `burn.tif` for `burn_frequency.tif`), plus the results tables in this repository. Set `DATA_DIR`, `REPO_DIR` and `OUT_DIR` to use other folders.

**Needs:** numpy, pandas, geopandas, rasterio, shapely, opencv-python, numba, matplotlib; the Inter and Fira Sans fonts.

**Projection:** Albers Equal Area (central meridian 8.5°E, standard parallels 6°N and 12°N), WGS 1984; Lake Chad in UTM zone 33N.

**Reading the maps:** relief shading is exaggerated so landforms show at national scale. On the 3D maps, height shows the data value (elevation on *Relief of Nigeria in 3D*).
