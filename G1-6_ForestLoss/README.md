# G1-6 · Where Nigeria's Forests Fell, 2001–2024

**How much of Nigeria's forest has been cleared since 2000, where, and when?**

Five maps of 24 years of Landsat-based forest loss: the share and the area each state lost, the year each state lost the most, and a close look at the three most forested southern states, Cross River, Ondo and Edo.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#where-nigerias-forests-fell](https://progress-akpan-portfolio.vercel.app/gallery/#where-nigerias-forests-fell)

![Where Nigeria's Forests Fell](previews/MG06_Map1_PercentLost_3D.jpg)

## Key findings

| Measure | Result |
| --- | --- |
| Forest in 2000 (≥30 % tree cover) | **100,413 km²** |
| Forest lost, 2001–2024 | **14,387 km² (14.3 %)** |
| Worst year | **2017: 1,711 km²** |
| Average loss per year, 2001–2008 vs 2017–2024 | **244 km² → 1,089 km²** |
| Most forest lost | Edo (3,400 km²), Taraba (1,643 km²), Cross River (1,419 km²), Ondo (1,379 km²), Ogun (1,109 km²) |
| Largest share lost (states with ≥5,000 km² of forest) | **Edo, 32.6 %** |
| Most forest in 2000 | Taraba (15,473 km²), Cross River (12,610 km²), Edo (10,437 km²), Ondo (10,301 km²) |
| Cross River, Ondo and Edo together | 33,348 km² of forest in 2000 (33 % of Nigeria's); 43 % of national loss |

Clearing has sped up: the last eight years saw more than four times the yearly loss of the first eight, and 18 of the 25 states with meaningful forest lost the most in a single year after 2016. Full table: [`results_forest_loss_by_state.csv`](results_forest_loss_by_state.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Where Nigeria's Forests Fell](previews/MG06_Map1_PercentLost_3D.jpg) | Share of each state's year-2000 forest lost, in 3D |
| 2 | [How Much Forest Each State Lost](previews/MG06_Map2_AreaLost_3D.jpg) | Forest lost in km² by state, in 3D |
| 3 | [When Each State's Forest Fell Fastest](previews/MG06_Map3_PeakYear_3D.jpg) | Each state's peak year of loss; height = km² cleared that year |
| 4 | [The Forests That Remain](previews/MG06_Map4_ForestRemaining_Relief.jpg) | Cross River, Ondo and Edo: year-2000 forest still standing vs cleared |
| 5 | [When the Forest Fell](previews/MG06_Map5_LossYear_Relief.jpg) | Cross River, Ondo and Edo: year each 30 m forest pixel was cleared |

## Method

1. **Data:** Hansen/UMD Global Forest Change v1.12 (`UMD/hansen/global_forest_change_2024_v1_12`), 30 m, loss years 2001–2024.
2. **Forest in 2000:** `treecover2000 ≥ 30 %`.
3. **Loss:** `loss = 1` inside year-2000 forest; the loss year is `lossyear + 2000`.
4. **State statistics:** forest and loss area from `ee.Image.pixelArea()` at 30 m, summed per state (FAO GAUL 2015 level 1) in a batch export (`tileScale: 4`), with one column per loss year.
5. **Focus rasters:** `loss_year` (byte, 1–24 = 2001–2024, 0 = no loss) and `forest2000` (byte) for Cross River, Ondo and Edo in EPSG:32632 at 30 m. The focus maps show them on a 220 m display grid.
6. **States with little forest:** 12 northern states had under 100 km² of forest in 2000, so their "% lost" is not meaningful; maps 1 and 3 hatch them.
7. **Shapefile fix:** GAUL level-1 geometries carry stray line pieces, which shapefiles reject; the script keeps only the polygon parts for the SHP export.

"Loss" here means tree-cover removal at 30 m. It includes plantation harvest and farm clearing as well as deforestation, and the dataset's methods changed over time, so year-to-year changes should be read as broad trends.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` still draws the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_06_ForestLoss.js`](MapGallery_06_ForestLoss.js) | Earth Engine script: analysis, Console checks and all exports to Google Drive |
| [`render_layouts.py`](render_layouts.py) | Python (rasterio, geopandas, matplotlib) script that draws the five layouts from the exports |
| `results_forest_loss_by_state.csv` | Per-state forest, loss, % lost and yearly loss |
| `previews/` | Compressed previews of the five maps |
| `maps/` | The finished maps: 300 dpi PNG and PDF |

### Reproduce it

1. Run `MapGallery_06_ForestLoss.js` in the [Earth Engine Code Editor](https://code.earthengine.google.com) and start the four export tasks.
2. Download the `GEE_MapGallery_06_ForestLoss` folder from Google Drive.
3. `DATA_DIR=path/to/GEE_MapGallery_06_ForestLoss python render_layouts.py maps`

## Data credits

Hansen, M. C. et al. (2013), *Science* 342: 850–853, Global Forest Change 2000–2024 v1.12 (University of Maryland) · FAO GAUL 2015 · Processed in Google Earth Engine. Maps: Progress Peter Akpan, March 2025.
