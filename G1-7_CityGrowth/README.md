# G1-7 · How Nigeria's Cities Grew, 1975–2030

**When did each part of four Nigerian cities first become built up?**

Five maps of built-up land within 30 km of Abuja, Kano, Port Harcourt and Onitsha: one overview and one page per city, each 100 m cell coloured by the five-year epoch in which it was first built.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#how-nigerias-cities-grew](https://progress-akpan-portfolio.vercel.app/gallery/#how-nigerias-cities-grew)

![How Nigeria's Cities Grew](previews/MG07_Map1_FourCities_3D.jpg)

## Key findings

Built-up area within 30 km of each centre (km²):

| City | 1975 | 2000 | 2020 | 2030 (modelled) | Growth 1975–2020 |
| --- | --- | --- | --- | --- | --- |
| Abuja | 46.5 | 177.3 | 478.0 | 512.3 | **10.3×** |
| Kano | 134.3 | 291.8 | 470.3 | 514.3 | 3.5× |
| Port Harcourt | 138.2 | 232.1 | 401.7 | 415.1 | 2.9× |
| Onitsha | 306.3 | 487.1 | 628.8 | 648.1 | 2.1× |

Abuja, the capital built from the late 1970s, grew fastest: 63 % of its 2020 built land is newer than 2000, and its biggest five-year jump was 2000–2005 (+99 km²). Onitsha's ring, which takes in Nnewi and the towns around it, holds the most built land. Full table: [`results_built_area_by_epoch.csv`](results_built_area_by_epoch.csv).

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [How Nigeria's Cities Grew](previews/MG07_Map1_FourCities_3D.jpg) | Built-up share (height) and first-built epoch (colour) for all four cities |
| 2 | [Abuja](previews/MG07_Map2_Abuja_3D.jpg) | Built-up share and first-built epoch within 30 km of Abuja, in 3D |
| 3 | [Kano](previews/MG07_Map3_Kano_3D.jpg) | The same for Kano |
| 4 | [Port Harcourt](previews/MG07_Map4_PortHarcourt_3D.jpg) | The same for Port Harcourt |
| 5 | [Onitsha](previews/MG07_Map5_Onitsha_3D.jpg) | The same for Onitsha |

## Method

1. **Data:** JRC GHSL P2023A GHS-BUILT-S (`JRC/GHSL/P2023A/GHS_BUILT_S`), built-up surface in m² per 100 m cell, 5-year epochs 1975–2030.
2. **Built:** `built_surface ≥ 1,000 m²` (10 % of the cell).
3. **First-built epoch:** the earliest epoch in which a cell is built; never-built cells are masked (0 in the GeoTIFFs). 1975 means "1975 or earlier".
4. **Built-up area:** built cells × pixel area per city and epoch, in EPSG:32632 at 100 m, inside a 30 km buffer of each centre.
5. **Modelled epochs:** GHSL's 2025 and 2030 layers are projections, flagged `modelled = true` in the table and shown in blue.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_07_CityGrowth.js`](MapGallery_07_CityGrowth.js) | Earth Engine script: analysis, Console chart and all exports to Google Drive |
| [`render_layouts.py`](render_layouts.py) | Python script that draws the five layouts from the exports |
| `results_built_area_by_epoch.csv` | Built-up km² per city and epoch |
| `previews/` · `maps/` | Compressed previews and the finished 300 dpi PNG and PDF maps |

### Reproduce it

1. Run `MapGallery_07_CityGrowth.js` in the Earth Engine Code Editor and start the six export tasks.
2. Download `GEE_MapGallery_07_CityGrowth` from Google Drive (and the G1-6 `forest_loss_by_state.shp` for state lines).
3. `DATA_DIR=path/to/GEE_MapGallery_07_CityGrowth STATES_SHP=path/to/forest_loss_by_state.shp python render_layouts.py maps`

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals; in a 3D view, height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). `render_layouts.py` still draws the flat versions.

## Data credits

European Commission JRC, GHSL Data Package 2023 (GHS-BUILT-S R2023A) · FAO GAUL 2015 · Processed in Google Earth Engine. Maps: Progress Peter Akpan, July 2025.
