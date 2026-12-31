# G1-8 · Nigeria at 10 m: Land Cover

**What covers Nigeria's land, and how does it change from state to state?**

Four maps from ESA WorldCover 2021: the national picture, Port Harcourt at full 10 m resolution, each state's main land cover, and where Nigeria farms.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#nigeria-at-10-m](https://progress-akpan-portfolio.vercel.app/gallery/#nigeria-at-10-m)

![Nigeria's Land Cover in Relief](previews/MG08_Map1_NationalLandCover_Relief.jpg)

## Key findings

| Class | Area (km²) | Share of Nigeria |
| --- | --- | --- |
| Cropland | 319,601 | **35.2 %** |
| Grassland | 211,003 | 23.2 % |
| Tree cover | 195,907 | 21.6 % |
| Shrubland | 141,008 | 15.5 % |
| Built-up | 15,203 | 1.7 % |
| Mangroves | 9,157 | 1.0 % |
| Water | 7,134 | 0.8 % |
| Herbaceous wetland | 6,024 | 0.7 % |
| Bare / sparse | 3,942 | 0.4 % |

- Tree cover is the largest class in 19 states, mostly in the south; cropland in 15, mostly in the north. Ondo has the highest tree-cover share (83 %), Jigawa the highest cropland share (79 %).
- Lagos is the most built-up state (25.9 %). Bayelsa (35.5 %), Rivers (23.4 %) and Delta (17.9 %) hold most of the mangroves.
- In the 40 × 40 km Port Harcourt window: tree cover 441 km², mangroves 397 km², built-up 326 km², grassland 270 km², water 146 km².

Shares are from the per-state totals in [`results_landcover_by_state.csv`](results_landcover_by_state.csv) (908,977 km² in all).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Nigeria's Land Cover in Relief](previews/MG08_Map1_NationalLandCover_Relief.jpg) | National land cover over shaded relief |
| 2 | [Port Harcourt at 10 m](previews/MG08_Map2_PortHarcourt10m_3D.jpg) | 40 × 40 km window: main class (colour) and built-up share (height) per 0.1 km² hexagon |
| 3 | [Each State's Main Land Cover](previews/MG08_Map3_MainClassByState_3D.jpg) | Largest class in each state (colour) and its share (height) |
| 4 | [Where Nigeria Farms](previews/MG08_Map4_CroplandShare_3D.jpg) | Cropland share by state, in 3D |

## Method

1. **Data:** ESA WorldCover v200 (`ESA/WorldCover/v200`), band `Map`, 2021, 11 classes, 10 m.
2. **National raster:** 30 m in EPSG:4326, the mode of each 3 × 3 block of 10 m pixels (`reduceResolution`, `maxPixels: 1024`).
3. **Inset:** a 40 × 40 km box around Port Harcourt (7.0498° E, 4.8156° N) at full 10 m in EPSG:32632.
4. **Class areas:** `pixelArea()` grouped by class at native 10 m, per state (FAO GAUL 2015 level 1) and nationally.
5. **Print preview:** the 30 m national GeoTIFF is 112 MB, so the national page is drawn from a 300 m copy made by Earth Engine's own downsampling. Areas are always from the 10 m data.
6. **Legend:** official WorldCover colours (`results_legend.csv`). Snow/ice and moss/lichen do not occur in Nigeria.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` still draws the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_08_LandCover.js`](MapGallery_08_LandCover.js) | Earth Engine script: analysis, Console checks and all exports to Google Drive |
| [`render_layouts.py`](render_layouts.py) | Python script that draws the four layouts from the exports |
| `results_landcover_by_state.csv` · `results_legend.csv` | Class areas per state and the legend |
| `previews/` · `maps/` | Compressed previews and the finished 300 dpi PNG and PDF maps |

### Reproduce it

1. Run `MapGallery_08_LandCover.js` in the Earth Engine Code Editor and start the export tasks.
2. Download `GEE_MapGallery_08_LandCover` from Google Drive (and the G1-6 `forest_loss_by_state.shp` for state outlines).
3. `DATA_DIR=path/to/GEE_MapGallery_08_LandCover STATES_SHP=path/to/forest_loss_by_state.shp python render_layouts.py maps`

## Data credits

Zanaga, D. et al. (2022), ESA WorldCover 10 m 2021 v200 · FAO GAUL 2015 · Processed in Google Earth Engine. Maps: Progress Peter Akpan, October 2026.
