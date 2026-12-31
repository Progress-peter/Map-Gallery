# G1-5 · Rainfall Gradient and Anomaly

**How does rainfall change from coast to Sahel, and how did 2025 compare with normal?**

Four maps of Nigeria's rainfall from CHIRPS daily data: the 1991–2020 normal, the 2025 total, the 2025 anomaly per pixel, and the 2025 anomaly per state.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#rainfall-gradient-and-anomaly](https://progress-akpan-portfolio.vercel.app/gallery/#rainfall-gradient-and-anomaly)

![A Wet North, a Dry South: rainfall anomaly 2025](previews/MG05_Map3_RainfallAnomaly_3D.jpg)

## Key findings

| Measure | Result |
| --- | --- |
| Nigeria average rainfall, 1991–2020 | **1,233 mm a year** |
| Nigeria average rainfall, 2025 | **1,197 mm** (about 2.9% below normal) |
| Wettest state (normal) | **Bayelsa: 3,135 mm a year** |
| Driest state (normal) | **Yobe: 554 mm a year**, nearly six times less than Bayelsa |
| Wetter than normal in 2025 | Yobe (+20.7%), Jigawa (+16.1%), Katsina (+15.8%), Sokoto (+13.7%), Borno (+13.6%) |
| Drier than normal in 2025 | Imo (−14.7%), Anambra (−13.9%), Delta (−12.8%), Niger (−12.5%), Edo (−12.5%) |
| States at least 10% wetter / drier | **7** (all northern) / **9** (south and Middle Belt) |

Rainfall falls steadily from more than 3,000 mm on the Niger Delta coast to under 600 mm in the far northeast. In 2025 the pattern split: the Sahel states were clearly wetter than normal, while much of the south and the Middle Belt was drier. Full table: [`results_rain_by_state.csv`](results_rain_by_state.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Nigeria's Rainfall Gradient](previews/MG05_Map1_RainfallClimatology_Relief.jpg) | Average yearly rainfall, 1991–2020 (mm) |
| 2 | [Rainfall in 2025](previews/MG05_Map2_Rainfall2025_Relief.jpg) | Total rainfall, January–December 2025 (mm), same classes as Map 1 |
| 3 | [A Wet North, a Dry South](previews/MG05_Map3_RainfallAnomaly_3D.jpg) | 2025 rainfall as % above or below the 1991–2020 average, in 3D per 100 km² hexagon |
| 4 | [2025 Rainfall by State](previews/MG05_Map4_StateAnomaly_3D.jpg) | 2025 anomaly per state, labelled, in 3D |

## Method

1. **Data:** CHIRPS v2.0 daily rainfall (0.05°, about 5.5 km), `UCSB-CHG/CHIRPS/DAILY`. Analysis in EPSG:4326 at 5,566 m.
2. **Normal (climatology):** the yearly total for each year 1991–2020, then the mean of those 30 totals.
3. **Target year:** 2025, after checking it has all 365 daily images (the script falls back to 2024 if not).
4. **Pixel anomaly:** (2025 total − normal) ÷ normal × 100.
5. **State anomaly:** each state's mean normal and mean 2025 total (FAO GAUL 2015 level 1), then (2025 − normal) ÷ normal × 100. Each state's % can be checked against its two rainfall columns. The national 2.9% shortfall uses the same method; the average of all pixel anomalies is +0.6%, pulled up by large percentage gains in the dry north.
6. **Shapefile fix:** some GAUL level-1 geometries carry stray line pieces, which shapefiles reject; the script keeps only the polygon parts for the SHP export.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` and the ArcPy builder still draw the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_05_Rainfall.js`](MapGallery_05_Rainfall.js) | Earth Engine script: the full analysis, Console summaries and all exports to Google Drive |
| [`Rainfall_ArcGISPro_MapBuilder.py`](Rainfall_ArcGISPro_MapBuilder.py) | ArcPy script: loads the exports into ArcGIS Pro 3.x, clips the rasters, styles the layers, builds four A4 layouts (with degree labels on all sides) and exports PDF + PNG |
| [`render_layouts.py`](render_layouts.py) | Python (rasterio, geopandas, matplotlib) script that draws the four A4 layouts at 300 dpi, in WGS 1984 UTM Zone 32N with degree labels on all sides |
| `results_rain_by_state.csv` | Per-state normal, 2025 total and anomaly |
| `previews/` | Compressed previews of the four maps |
| `maps/` | The finished maps: 300 dpi PNG and PDF |

### Reproduce it

1. Run `MapGallery_05_Rainfall.js` in the [Earth Engine Code Editor](https://code.earthengine.google.com) and start the five export tasks.
2. Download the `GEE_MapGallery_05_Rainfall` folder from Google Drive.
3. **ArcGIS Pro:** in ArcGIS Pro 3.0+, set `DATA_DIR` in `Rainfall_ArcGISPro_MapBuilder.py` if you used a folder other than `C:\GIS\GEE_MapGallery_05_Rainfall`, then run it from the Python window:
   `exec(open(r"C:\GIS\GEE_MapGallery_05_Rainfall\Rainfall_ArcGISPro_MapBuilder.py", encoding="utf-8").read())`
4. **Or without ArcGIS Pro:** run `python render_layouts.py GEE_MapGallery_05_Rainfall Map_Exports` (needs numpy, geopandas, rasterio, pyproj, matplotlib and the Inter font).

## Data credits

UCSB Climate Hazards Center, CHIRPS v2.0 · FAO GAUL 2015 · Processed in Google Earth Engine. Maps: Progress Peter Akpan, April 2026.
