# G1-2 · Rivers and Basins of Nigeria

**Where does Nigeria's water flow, and which basins does it drain into?**

Four maps from one dataset: the river network by stream order, the major basins, the sub-basins and the relief that shapes them all.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#rivers-and-basins-of-nigeria](https://progress-akpan-portfolio.vercel.app/gallery/#rivers-and-basins-of-nigeria)

![Rivers of Nigeria](previews/MG02_Map1_Rivers.jpg)

## Key figures

| Measure | Result |
| --- | --- |
| River segments mapped (upstream area ≥ 500 km²) | **10,933** |
| Major basins draining Nigeria (HydroBASINS level 3) | **5** (4 to the Gulf of Guinea, 1 inland to Lake Chad) |
| Sub-basins (HydroBASINS level 5) | **58** |
| Mean elevation of the study area | **327 m** |
| Highest DEM value (Cameroon border highlands) | **2,357 m** |

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Rivers of Nigeria](previews/MG02_Map1_Rivers.jpg) | River network by stream order over shaded relief |
| 2 | [Major River Basins](previews/MG02_Map2_MajorBasins.jpg) | The five level 3 basins |
| 3 | [Sub-Basins](previews/MG02_Map3_SubBasins.jpg) | 58 level 5 sub-basins |
| 4 | [Relief of Nigeria](previews/MG02_Map4_Relief.jpg) | Elevation and hillshade with the largest rivers |

## Method

- Rivers: WWF HydroSHEDS Free-Flowing Rivers, filtered to reaches with ≥ 500 km² upstream area, clipped to Nigeria + 20 km buffer.
- Basins: WWF HydroBASINS levels 3 and 5. HydroBASINS stores only an ID per basin, so basin names on the maps are descriptive.
- Relief: Copernicus GLO-30 DEM resampled to 90 m; hillshade azimuth 315°, altitude 35°.
- Projection: EPSG:4326, 90 m.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_02_Rivers.js`](MapGallery_02_Rivers.js) | Earth Engine script: rivers, basins, DEM and hillshade exports |
| [`MG02_build_maps.py`](MG02_build_maps.py) | ArcPy script: builds the four styled layouts in ArcGIS Pro and exports PNG (300 dpi) + PDF |
| `previews/` | Compressed previews of the four maps |

## Data credits

WWF HydroSHEDS (Free-Flowing Rivers, HydroBASINS) · Copernicus DEM GLO-30 · FAO GAUL 2015 · Processed in Google Earth Engine.
