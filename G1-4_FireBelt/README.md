# G1-4 · The Fire Belt of Nigeria, 2001–2025

**Where and when does Nigeria burn?**

Four maps of 25 years of satellite-detected burned area across Nigeria: how often each place burned, the month it usually burns, which states burn most, and whether burning is rising or falling.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#the-fire-belt-of-nigeria](https://progress-akpan-portfolio.vercel.app/gallery/#the-fire-belt-of-nigeria)

![The Fire Belt of Nigeria: years burned, 2001–2025](previews/MG04_Map1_BurnFrequency_3D.jpg)

## Key findings

| Measure | Result |
| --- | --- |
| Average burned area per year, 2001–2025 | **78,728 km²** |
| Peak year | **2005: 131,526 km²** |
| Lowest year | **2014: 55,294 km²** |
| 2025 | **61,603 km²** |
| Average per year, 2001–2007 vs 2009–2025 | **105,283 km² → 67,295 km²** |
| Peak burn month | **January** (50.7% of burned land); December–February together 81.6% |
| States with the largest share burned per year | Niger (19.1%), Benue (16.0%), Borno (13.7%), Enugu (13.6%), Taraba (13.4%) |
| States with the most land burned per year | Niger (13,552 km²), Borno (9,797 km²), Taraba (8,101 km²) |
| States that burn least | Bayelsa (0.1%), Jigawa (0.1%), Akwa Ibom (0.3%), Imo (0.6%), Lagos (0.7%) |

The fire belt runs across the Guinea and Sudan savanna, from Kwara and Niger in the west to Borno and Taraba in the east. Burning follows the harmattan dry season and peaks in January; the far northeast burns earliest, in October–November. Burned area has fallen by about a third since the 2000s. Full tables: [`results_burned_by_state.csv`](results_burned_by_state.csv) and [`results_burned_by_year.csv`](results_burned_by_year.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [The Fire Belt of Nigeria](previews/MG04_Map1_BurnFrequency_3D.jpg) | Mean years burned out of 25, in 3D per 100 km² hexagon |
| 2 | [When Nigeria Burns](previews/MG04_Map2_PeakBurnMonth_Relief.jpg) | Peak burn month (most common month of burning) |
| 3 | [Which States Burn Most](previews/MG04_Map3_StatePercentBurned_3D.jpg) | Average share of each state burned per year (%), in 3D |
| 4 | [Is Nigeria Burning Less?](previews/MG04_Map4_BurnedAreaTrend.jpg) | National burned area per year + the ten states with the most land burned |

## Method

1. **Data:** MODIS MCD64A1 v6.1 monthly burned area (500 m). `BurnDate` is the day of year a pixel burned; 0 means not burned. All 300 monthly images for 2001–2025 were available.
2. **Burned each year:** a pixel counts as burned in a year if any month has `BurnDate > 0`.
3. **Burn frequency:** the number of years burned, 0–25.
4. **Peak burn month:** the mode of the calendar month across every monthly image where `BurnDate > 0`.
5. **Burned area:** yearly burned pixels × pixel area, summed per state (FAO GAUL 2015 level 1) and for Nigeria, in EPSG:4326 at 500 m. State shares use the pixel-summed state area (Nigeria: 908,972 km²).
6. **Shapefile fix:** some GAUL level-1 geometries carry stray line pieces, which shapefiles reject; the script keeps only the polygon parts for the SHP export.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` and the ArcPy builder still draw the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_04_FireBelt.js`](MapGallery_04_FireBelt.js) | Earth Engine script: the full analysis, Console summaries, chart and all exports to Google Drive |
| [`FireBelt_ArcGISPro_MapBuilder.py`](FireBelt_ArcGISPro_MapBuilder.py) | ArcPy script: loads the exports into ArcGIS Pro 3.x, clips the rasters, styles the layers, builds four A4 layouts (with degree labels on all sides) and exports PDF + PNG |
| [`render_layouts.py`](render_layouts.py) | Python (rasterio, geopandas, matplotlib) script that draws the same four layouts outside ArcGIS Pro |
| `results_burned_by_*.csv` | Per-state and per-year results |
| `previews/` | Compressed previews of the four maps |
| `maps/` | The finished maps: 300 dpi PNG and PDF |

### Reproduce it

1. Run `MapGallery_04_FireBelt.js` in the [Earth Engine Code Editor](https://code.earthengine.google.com) and start the five export tasks.
2. Download the `GEE_MapGallery_04_FireBelt` folder from Google Drive and unzip it to `C:\GIS\GEE_MapGallery_04_FireBelt`.
3. In ArcGIS Pro 3.0+, set `DATA_DIR` in `FireBelt_ArcGISPro_MapBuilder.py` if you used another folder, then run it from the Python window:
   `exec(open(r"C:\GIS\GEE_MapGallery_04_FireBelt\FireBelt_ArcGISPro_MapBuilder.py", encoding="utf-8").read())`

Note: `burn_frequency.tif` and `peak_burn_month.tif` use 0 for "never burned" and for outside Nigeria. The ArcPy builder clips both rasters to Nigeria and sets 0 as NoData, so unburned land shows through as a grey "No burn detected" layer.

## Data credits

NASA LP DAAC, MODIS MCD64A1 v6.1 · FAO GAUL 2015 · Processed in Google Earth Engine. Maps: Progress Peter Akpan, April 2026.
