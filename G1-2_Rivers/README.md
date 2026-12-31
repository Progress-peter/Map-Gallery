# G1-2 · Rivers and Basins of Nigeria

**Where does Nigeria's water flow, and which basins does it drain into?**

Five maps from one dataset: the river network by stream order, the major basins, the sub-basins, and the relief that shapes them all, flat and in 3D.

**Live project:** [progress-akpan-portfolio.vercel.app/gallery/#rivers-and-basins-of-nigeria](https://progress-akpan-portfolio.vercel.app/gallery/#rivers-and-basins-of-nigeria)

![Rivers of Nigeria](previews/MG02_Map1_Rivers_Relief.jpg)

## Key figures

| Measure | Result |
| --- | --- |
| River segments mapped (upstream area ≥ 500 km²) | **10,933** |
| Major basins draining Nigeria (HydroBASINS level 3) | **5** (4 to the Gulf of Guinea, 1 inland to Lake Chad) |
| Sub-basins inside Nigeria (HydroBASINS level 5) | **53** (the export also holds 5 that lie only in the 20 km buffer) |
| Mean elevation of the study area | **327 m** |
| Highest ground in Nigeria (240 m DEM cells, Cameroon border highlands) | **2,400 m** |

## The maps

| # | Map | Shows |
| --- | --- | --- |
| 1 | [Rivers of Nigeria](previews/MG02_Map1_Rivers_Relief.jpg) | River network by stream order over shaded relief |
| 2 | [Major River Basins](previews/MG02_Map2_MajorBasins_Relief.jpg) | The five level 3 basins |
| 3 | [Sub-Basins](previews/MG02_Map3_SubBasins_Relief.jpg) | 53 level 5 sub-basins |
| 4 | [Relief of Nigeria](previews/MG02_Map4_Relief_Relief.jpg) | Elevation colours over shaded relief, with the largest rivers |
| 5 | [Relief of Nigeria in 3D](previews/MG02_Map4_Relief_3D.jpg) | Mean elevation per 100 km² hexagon |

## Method

- Rivers: WWF HydroSHEDS Free-Flowing Rivers, filtered to reaches with ≥ 500 km² upstream area, clipped to Nigeria + 20 km buffer.
- Basins: WWF HydroBASINS levels 3 and 5. HydroBASINS stores only an ID per basin, so basin names on the maps are descriptive.
- Relief: Copernicus GLO-30 DEM resampled to 90 m; hillshade azimuth 315°, altitude 35°.
- Projection: exports in EPSG:4326, 90 m; relief and 3D maps in Albers Equal Area.

## Relief and 3D editions

The maps ending in `_Relief` or `_3D` were redrawn in December 2026 from the same data as the originals: raised relief from the Copernicus GLO-30 DEM, or a 3D view in which height shows the data value. They replace the earlier flat versions, which remain in this repository's history. Scripts: [`relief_3d_scripts/`](../relief_3d_scripts/). The ArcPy builder still draws the flat versions.

## Files

| File | What it does |
| --- | --- |
| [`MapGallery_02_Rivers.js`](MapGallery_02_Rivers.js) | Earth Engine script: rivers, basins, DEM and hillshade exports |
| [`MG02_build_maps.py`](MG02_build_maps.py) | ArcPy script: builds the four styled layouts in ArcGIS Pro and exports PNG (300 dpi) + PDF |
| `previews/` | Compressed previews of the five maps |
| `maps/` | The relief and 3D maps: 300 dpi PNG and PDF |

## Data credits

WWF HydroSHEDS (Free-Flowing Rivers, HydroBASINS) · Copernicus DEM GLO-30 · FAO GAUL 2015 · Processed in Google Earth Engine.
