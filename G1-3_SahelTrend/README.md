# G1-3 · Sahel Greening or Browning, 2001–2025

**Is northern Nigeria getting greener or browner, and where is the change statistically real?**

Five maps of 25 rainy seasons of satellite greenness across ten northern states (Sokoto, Kebbi, Zamfara, Katsina, Kano, Jigawa, Yobe, Borno, Bauchi, Gombe).

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#sahel-greening-or-browning](https://progress-akpan-portfolio.vercel.app/gallery/#sahel-greening-or-browning)

![NDVI change per decade](previews/MG03_Map1_NDVITrend_Relief.jpg)

## Key findings

| Measure | Result |
| --- | --- |
| Mean NDVI change across the 10 states | **+0.012 per decade** |
| Area with significant greening (p < 0.05) | **38.2%** |
| Area with significant browning (p < 0.05) | **16.4%** |
| Mean July–October NDVI, 2001–2025 | **0.50** |
| Fastest-greening states | Borno (+0.030), Katsina (+0.030), Zamfara (+0.029) |
| States with net decline | Gombe (−0.020), Kebbi (−0.015), Bauchi (−0.009) |
| Strongest net-greening LGA | Kankara, Katsina (+91 pts) |
| Strongest net-browning LGA | Kano Municipal, Kano (−87 pts) |

The far north is greening; browning is concentrated along the southern edge of the study area (Kebbi, Bauchi, Gombe) and in central Kano city, where urban growth is the most likely cause. Full tables: [`results_trend_by_state.csv`](results_trend_by_state.csv) and [`results_trend_by_lga.csv`](results_trend_by_lga.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Is the Sahel greening or browning?](previews/MG03_Map1_NDVITrend_Relief.jpg) | NDVI change per decade (Sen's slope) |
| 2 | [Where the change is statistically real](previews/MG03_Map2_TrendClass_Relief.jpg) | Significant greening, browning or no trend, over raised relief |
| 3 | [The baseline](previews/MG03_Map3_MeanNDVI_Relief.jpg) | Mean July–October NDVI, 2001–2025 |
| 4 | [State scorecard](previews/MG03_Map4_StateScorecard_3D.jpg) | Change per state in 3D + share greening / browning |
| 5 | [Local hotspots by LGA](previews/MG03_Map5_LGABalance_3D.jpg) | Net greening balance for 239 LGAs, in 3D |

## Method

1. **Data:** MODIS MOD13Q1 v061 (250 m, 16-day NDVI). NDVI × 0.0001; only pixels with `SummaryQA ≤ 1` (good or marginal) kept.
2. **Yearly composites:** mean growing-season NDVI (July–October) for each year 2001–2025, giving 25 values per pixel.
3. **Trend:** Sen's slope (`ee.Reducer.sensSlope`) of NDVI against year, × 10 for change per decade.
4. **Significance:** Mann-Kendall test. `ee.Reducer.kendallsCorrelation` returns a valid tau, but its `p-value` band is fully masked in image mode, so the two-sided p-value is computed from tau with the normal approximation:
   `S = τ·n(n−1)/2`, `Var(S) = n(n−1)(2n+5)/18`, `Z = (|S|−1)/√Var(S)`, `p = erfc(Z/√2)`.
5. **Classes:** significant greening (p < 0.05, slope > 0), significant browning (p < 0.05, slope < 0), no significant trend.
6. **Quality rule:** pixels need at least 20 of 25 valid years (0.15% of pixels fail).
7. **Zonal statistics:** mean slope and % area greening / browning per state and per LGA (FAO GAUL 2015 levels 1 and 2).

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` and the ArcPy builder still draw the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_03_SahelTrend.js`](MapGallery_03_SahelTrend.js) | Earth Engine script: the full analysis and all exports to Google Drive |
| [`SahelTrend_ArcGISPro_MapBuilder.py`](SahelTrend_ArcGISPro_MapBuilder.py) | ArcPy script: loads the exports into ArcGIS Pro 3.x, clips the rasters, styles the layers, builds five A3 layouts and exports PDF + PNG |
| [`render_layouts.py`](render_layouts.py) | Python (rasterio, geopandas, matplotlib) script that draws the same five layouts outside ArcGIS Pro |
| `results_trend_by_*.csv` | Per-state and per-LGA results |
| `previews/` | Compressed previews of the five maps |
| `maps/` | The relief and 3D maps: 300 dpi PNG and PDF |

### Reproduce it

1. Run `MapGallery_03_SahelTrend.js` in the [Earth Engine Code Editor](https://code.earthengine.google.com) and start the six export tasks.
2. Download the `GEE_MapGallery_03_SahelTrend` folder from Google Drive.
3. In ArcGIS Pro 3.0+, set `DATA_DIR` in `SahelTrend_ArcGISPro_MapBuilder.py` and run it from the Python window:
   `exec(open(r"C:\GIS\GEE_MapGallery_03_SahelTrend\SahelTrend_ArcGISPro_MapBuilder.py").read())`

Note: Earth Engine writes masked pixels in `trend_class.tif` as 0 (the "no trend" code) despite the NoData setting, so the raster must be clipped to the state boundaries before mapping. The ArcPy builder does this automatically.

## Data credits

NASA LP DAAC, MODIS MOD13Q1 v061 · FAO GAUL 2015 · Processed in Google Earth Engine.
