# G1-1 · Lake Chad's Shrinking Shoreline

**How much open water does Lake Chad hold, and how has its shoreline moved since the 1980s?**

Four maps of surface water across the Lake Chad basin, where Nigeria, Niger, Chad and Cameroon meet, from 38 years of Landsat-based records (JRC Global Surface Water, 1984–2021) and a 2025 Landsat 8/9 water-frequency map.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#lake-chad-shrinking-shoreline](https://progress-akpan-portfolio.vercel.app/gallery/#lake-chad-shrinking-shoreline)

![How often is there water? Lake Chad, 1984–2021](previews/MG01_Map1_Occurrence_3D.jpg)

## Key findings

| Measure | Result |
| --- | --- |
| Area that held water at least once, 1984–2021 | **≈ 7,600 km²** |
| Open water in 2000 (JRC, seasonal + permanent) | **4,604 km²** |
| Open water in 2010 (JRC) | **3,122 km²** |
| Open water in 2021 (JRC), the largest year in the record | **5,838 km²** |
| Water in 2025 (Landsat 8/9 MNDWI frequency) | **8,227 km²** (6,443 km² permanent, 1,784 km² seasonal) |
| Landsat 8/9 scenes used for 2025 | **399** |
| Years with no usable JRC data over the lake | 1988–1990 and 1992–1997 |

Lake Chad shrank dramatically in the droughts of the 1970s and 80s, and the satellite record starts close to that low point. Since 2000 the open water has fluctuated between about 2,200 and 5,800 km² and has grown in recent years, with the northern pool between N'Guigmi and Bosso refilling. Only the southern pool, south of Bol, holds water almost every year.

The 2025 figure uses a different method from the JRC record (a simpler MNDWI water test on one year of images), so compare it with caution: it is a separate snapshot, not the next point in the series. Full tables: [`results_annual_water_area.csv`](results_annual_water_area.csv) (1985–2021, 30 m) and [`results_water_area_2025_landsat.csv`](results_water_area_2025_landsat.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [How often is there water?](previews/MG01_Map1_Occurrence_3D.jpg) | JRC water occurrence, 1984–2021 (% of months with water), in 3D per 10 km² hexagon |
| 2 | [Where water was gained and lost](previews/MG01_Map2_Transition_3D.jpg) | Net area that gained or lost water, first vs last year, per 10 km² hexagon, in 3D |
| 3 | [Lake Chad's shifting shoreline](previews/MG01_Map3_Shoreline_3D.jpg) | Water extent in 1985, 2000, 2010, 2021 (JRC) and 2025 (Landsat), as five 3D panels |
| 4 | [Lake Chad in 2025](previews/MG01_Map4_Frequency2025_3D.jpg) | How often Landsat 8/9 saw water in 2025, per 10 km² hexagon, in 3D |

## Method

1. **Study area:** lon 12.8–15.8°E, lat 12.2–14.6°N, projected to WGS 84 / UTM zone 33N (EPSG:32633) at 30 m.
2. **Long-term record:** JRC Global Surface Water 1.4. *Occurrence* (0–100 %) and *transition* (10 classes) are clipped to the study area.
3. **Annual area:** from `JRC/GSW1_4/YearlyHistory`, seasonal (`waterClass = 2`) and permanent (`waterClass = 3`) water summed with `ee.Image.pixelArea()` for every year 1985–2021. The `nodata_km2` column records how much of the lake's footprint had no observations that year; treat years with large gaps (1985, 1988–1997, 2009) as incomplete.
4. **2025 water frequency:** Landsat 8 and 9 Collection 2 Level-2 scenes for 2025, cloud, cirrus and shadow masked with `QA_PIXEL`, scaled (SR × 0.0000275 − 0.2). Water where MNDWI = (SR_B3 − SR_B6)/(SR_B3 + SR_B6) > 0; frequency = water observations ÷ clear observations. Seasonal = 0.25–0.75, permanent ≥ 0.75.
5. **Shorelines (Map 3):** each year's water mask (JRC `waterClass ≥ 2`, Landsat frequency ≥ 0.25) is generalised into one shoreline: gaps under 2 km merged and parts or holes under 5 km² removed. This matches *Aggregate Polygons* (2 km) followed by *Smooth Polygon* (PAEK, 1 km) in ArcGIS Pro; without it, the dune-corridor channels produce tens of thousands of tiny outlines.

### Limitations

- The JRC series has whole years with no data over the lake, and the 1985 outline is incomplete for that reason, not because the lake was tiny.
- MNDWI can miss water under reeds and floating vegetation, which are widespread in Lake Chad, and treats some wet, bare ground as water.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` and the ArcPy builder still draw the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_01_LakeChad.js`](MapGallery_01_LakeChad.js) | Earth Engine script: the analysis, annual areas and all exports to Google Drive |
| [`MapGallery_01_LakeChad_LayoutInputs.js`](MapGallery_01_LakeChad_LayoutInputs.js) | Earth Engine script: 30 m tiled water masks and frequency, backdrop image and borders used by the layouts |
| [`LakeChad_ArcGISPro_MapBuilder.py`](LakeChad_ArcGISPro_MapBuilder.py) | ArcPy script: mosaics and styles the exports, generalises the shorelines, builds four A4 layouts and exports PDF + PNG |
| [`render_layouts.py`](render_layouts.py) | Python (rasterio, scipy, matplotlib) script that draws the four published layouts outside ArcGIS Pro, at 300 dpi |
| `results_*.csv` | Annual water area 1985–2021 and the 2025 Landsat figures |
| `previews/` | Compressed previews of the four maps |
| `maps/` | The relief and 3D maps: 300 dpi PNG and PDF |

### Reproduce it

1. Run `MapGallery_01_LakeChad.js` in the [Earth Engine Code Editor](https://code.earthengine.google.com) and start the six export tasks; then run `MapGallery_01_LakeChad_LayoutInputs.js` and start its four tasks.
2. Download the `GEE_MapGallery_01_LakeChad` folder from Google Drive.
3. **ArcGIS Pro:** set `DATA_DIR` in `LakeChad_ArcGISPro_MapBuilder.py` and run it from the Python window (ArcGIS Pro 3.0+; Aggregate Polygons needs a Standard or Advanced licence):
   `exec(open(r"C:\GIS\LakeChad\LakeChad_ArcGISPro_MapBuilder.py").read())`
4. **Or Python:** rename the inputs as listed at the top of `render_layouts.py` and run `python render_layouts.py data out`.

## Data credits

Source: EC JRC / Google, Global Surface Water 1.4 (Pekel, J.-F., Cottam, A., Gorelick, N. & Belward, A. S., 2016, *Nature* 540, 418–422) · USGS Landsat 8/9 Collection 2 Level-2 · FAO GAUL 2015 · Processed in Google Earth Engine.
