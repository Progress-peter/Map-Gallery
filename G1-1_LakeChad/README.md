# G1-1 · Lake Chad's Shrinking Shoreline

**How much open water has Lake Chad lost, and where?**

Status: analysis and ArcGIS Pro map builder done; maps not yet published to the gallery.

## Method

- **Long-term record:** JRC Global Surface Water 1.4 (1984–2021), using water *occurrence* (how often each 30 m pixel was water) and *transition* (where water was gained or lost).
- **Recent extent:** Landsat 8/9 water frequency for 2025.
- **Study area:** lon 12.8–15.8°E, lat 12.2–14.6°N (Nigeria, Niger, Chad and Cameroon shores), UTM 33N (EPSG:32633), 30 m.
- **Outputs:** occurrence and transition rasters, yearly water-extent polygons, annual water-area tables.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_01_LakeChad.js`](MapGallery_01_LakeChad.js) | Earth Engine script: analysis and exports to Google Drive |
| [`LakeChad_ArcGISPro_MapBuilder.py`](LakeChad_ArcGISPro_MapBuilder.py) | ArcPy script: mosaics and styles the exports, dissolves shorelines by year, builds four layouts and exports PDF + PNG |

### Planned maps

1. Water occurrence, 1984–2021
2. Transition classes: where water was gained or lost
3. Shoreline by year: 1985, 2000, 2010, 2021 and 2025
4. 2025 water frequency: seasonal versus permanent water

## Data credits

EC JRC / Google, Global Surface Water 1.4 (Pekel et al., 2016) · USGS Landsat 8/9 · FAO GAUL 2015 · Processed in Google Earth Engine.
