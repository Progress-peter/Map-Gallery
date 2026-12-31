const PROJECTS = [{
  slug: 'lake-chad-shrinking-shoreline',
  set: 'G1-1', year: '2025', kind: 'Water & change',
  place: 'Lake Chad', locator: '/gallery/img/locator_lake_chad.svg', locAlt: 'Locator map of Africa with the Lake Chad study area highlighted',
  title: 'Lake Chad’s Shrinking Shoreline',
  summary: 'Four decades of surface water across the Lake Chad basin, where Nigeria, Niger, Chad and Cameroon meet. Four maps from satellite records.',
  intro: 'Four maps of one lake. The first shows how often each patch of ground held water between 1984 and 2021; the second shows where water was gained or lost; the third shows the water area in five years from 1985 to 2025; the fourth shows the lake in 2025. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Lake Chad, 12.8–15.8°E, 12.2–14.6°N', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'JRC Global Surface Water', 'Landsat 8/9'],
  data: 'Data: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016); USGS Landsat 8/9 Collection 2 Level-2; FAO GAUL 2015. Areas are from Google Earth Engine; the 2025 figures use a different method from the 1984–2021 record.',
  maps: [
    { file:'MG01_Map1_Occurrence_3D', dir:'land', title:'How Often Is There Water?', kind:'Water occurrence · 3D',
      alt:'3D map of Lake Chad in hexagons, taller and darker blue where water was present more often from 1984 to 2021',
      lede:'A deep-blue core south of Bol holds water almost all the time; the rest of the basin floods only some of the time.',
      stats:[['38 years','of Landsat observations, 1984–2021'],['~7,600 km²','held water at least once in the study area'],['10 km²','hexagons, averaged from 30 m pixels']],
      paras:['Lake Chad is less a single lake than a shifting mosaic of open water, reed swamp and flooded dune corridors. This map shows how often water was present across 38 years of satellite records: the taller and darker the hexagon, the more often it was water.',
        'The southern pool, south of Bol and east of Doro Gowon, is the only part that holds water almost permanently. The northern pool towards N’Guigmi and the archipelago of dune islands around Bol light up only in wetter years, which is why the lake’s outline changes so much from one decade to the next.',
        'Occurrence comes from the JRC Global Surface Water dataset, clipped to the study area and projected to UTM zone 33N in Google Earth Engine. Each hexagon is the average of its 30 m pixels, with never-water pixels counted as zero. Height shows how often there was water, not depth.'] },
    { file:'MG01_Map2_Transition_3D', dir:'more', title:'Where Water Was Gained and Lost', kind:'Water change · 3D',
      alt:'3D map of Lake Chad in hexagons, green where more land gained water than lost it between 1984 and 2021 and red where more was lost',
      lede:'Comparing the first and last years of the record, most of the basin gained water, because the record begins in the drought years of the 1980s.',
      stats:[['4,535 km²','gained water, first vs last year'],['569 km²','lost water'],['10 km²','hexagons, from 30 m pixels']],
      paras:['Every 30 m pixel is classed by comparing its water in the first year of the record with the last. For each hexagon, the map takes the area that gained water (new permanent, new seasonal, or seasonal turned permanent) and subtracts the area that lost it.',
        'Green hexagons gained water, and they fill the northern pool and the ground around Bol. That is not a sign the lake is growing year on year: the Landsat record starts in the mid-1980s, when drought had left Lake Chad at its smallest. The red ring around the southern pool marks open water that has since turned seasonal or dry.',
        'Height shows the size of the net change. The classes come from the JRC Global Surface Water transition layer; water that came and went within the record is left out of the balance.'] },
    { file:'MG01_Map3_Shoreline_3D', dir:'more', title:'Lake Chad’s Shifting Shoreline', kind:'Shoreline change · 3D',
      alt:'Five small 3D maps of Lake Chad with the water area raised as a slab in 1985, 2000, 2010, 2021 and 2025',
      lede:'The lake in five years: 1985, 2000, 2010, 2021 and 2025, when water reached furthest into the northern pool.',
      stats:[['4,604 km²','water in 2000 (JRC)'],['3,122 km²','water in 2010 (JRC)'],['5,838 km²','water in 2021 (JRC)']],
      paras:['Each panel shows the same ground, with the area under water raised as a slab so the changing outline is easy to compare. Blues run from dark (oldest) to light (newest); 2025 is orange because it was mapped with a different method.',
        'Water in each year was taken from the JRC annual water layer (seasonal plus permanent water) and, for 2025, from Landsat 8/9. All slabs are the same height, so only their shape and area carry meaning. Patches under 1 km² are not drawn, but they are counted in the km² figures.',
        'The 1985 area is small because the JRC record has large gaps that year, not because the lake was tiny. Areas above are 30 m totals from Google Earth Engine.'] },
    { file:'MG01_Map4_Frequency2025_3D', dir:'more', title:'Lake Chad in 2025', kind:'Water frequency · 3D',
      alt:'3D map of Lake Chad in 2025 in hexagons, taller and darker blue where satellites saw water more often',
      lede:'In 2025 the northern pool is full again, and most of the water is permanent rather than seasonal.',
      stats:[['6,443 km²','permanent water in 2025'],['1,784 km²','seasonal water in 2025'],['399','Landsat 8/9 scenes used']],
      paras:['This map counts how often cloud-free Landsat 8 and 9 images saw water at each pixel during 2025. The taller and darker the hexagon, the more often it was water. Water seen in 75% or more of clear views counts as permanent; 25–75% as seasonal.',
        'Water was detected with the MNDWI index (green against shortwave-infrared) after masking clouds and shadows, using 399 scenes over the year. Permanent water covers the southern pool, the islands around Bol and most of the northern pool between N’Guigmi and Bosso.',
        'This is a different method from the JRC record in Maps 1–3, so treat 2025 as a separate snapshot. MNDWI can also miss water hidden under reeds and floating plants, which are widespread in Lake Chad.'] }
  ]
}, {
  slug: 'rivers-and-basins-of-nigeria',
  place: 'Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-2', year: '2025', kind: 'Hydrology & terrain',
  title: 'Rivers and Basins of Nigeria',
  summary: 'Where Nigeria’s water flows, which basins it drains into, and the relief that shapes both. Five maps in raised relief and 3D.',
  intro: 'Five maps built from one dataset. The first traces every significant river by stream order; the second and third show the basins that water drains into, first at the national scale and then one level down; the fourth and fifth show the relief that explains them all, first shaded and then in 3D. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Nigeria + 20 km buffer', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'HydroSHEDS', 'Copernicus DEM'],
  data: 'Data: WWF HydroSHEDS (Free-Flowing Rivers, HydroBASINS), Copernicus DEM GLO-30, FAO GAUL 2015.',
  maps: [
    { file:'MG02_Map1_Rivers_Relief', dir:'rivers', title:'Rivers of Nigeria in Relief', kind:'Hydrology · Relief',
      alt:'Map of Nigeria’s river network drawn by stream order over raised relief',
      lede:'Every river draining at least 500 km² in Nigeria, drawn by stream order so the Niger and Benue read first and their tributaries fall back.',
      stats:[['10,933','river segments mapped'],['3–10','stream orders (3 = largest)'],['6,859 m³/s','highest long-term mean flow in the network']],
      paras:['Nigeria’s drainage is dominated by one system. The Niger enters from the north-west, the Benue arrives from Cameroon in the east, and the two meet at Lokoja before the combined river fans out into the Niger Delta. This map makes that hierarchy visible at a glance.',
        'I filtered the WWF HydroSHEDS Free-Flowing Rivers network in Google Earth Engine to every reach with an upstream area of at least 500 km², clipped to Nigeria plus a 20 km buffer. That left 10,933 river segments. Line weight and colour follow stream order, which HydroSHEDS ranks by discharge: order 3 is the largest river here, order 10 the smallest.',
        'The relief underneath is shaded from the Copernicus 30 m DEM, so you can see how the Jos and Mambilla highlands send water into the broad Niger and Benue valleys. Labels pick out the main systems: Sokoto–Rima, Komadugu-Yobe, Gongola, Cross River and Ogun.'] },
    { file:'MG02_Map2_MajorBasins_Relief', dir:'rivers', title:'Major River Basins of Nigeria in Relief', kind:'Hydrology · Relief',
      alt:'Map of the five major river basins that drain Nigeria, each in its own colour over raised relief',
      lede:'Five major basins drain Nigeria, and one of them, the Niger–Benue, covers most of the country.',
      stats:[['5','major basins (HydroBASINS level 3)'],['4','drain to the Gulf of Guinea'],['1','drains inland, to Lake Chad']],
      paras:['Where rain falls in Nigeria decides where it ends up. Water landing in the north-east flows towards Lake Chad and never reaches the sea. Almost everywhere else it ends in the Gulf of Guinea, through the Niger or one of the smaller coastal systems.',
        'The basins come from WWF HydroBASINS level 3, clipped to Nigeria in Google Earth Engine. HydroBASINS stores only an ID for each basin, so the names on this map are descriptive: Niger Basin, Lake Chad Basin, South-West Coastal Basins, South-East Coastal Basins and Cross River Basin.',
        'Rivers of order 3 to 6 sit on top so each basin’s main channel stays readable, with the terrain showing through the colours.'] },
    { file:'MG02_Map3_SubBasins_Relief', dir:'basins', title:'Sub-Basins of Nigeria in Relief', kind:'Hydrology · Relief',
      alt:'Raised-relief map of 53 sub-basins across Nigeria in soft alternating tints, outlined by the five major basins',
      lede:'One level down, the five major basins split into 53 sub-basins inside Nigeria: closer to the scale that catchment and flood studies work at.',
      stats:[['53','sub-basins (HydroBASINS level 5)'],['5','parent basins they nest inside'],['3–5','stream orders drawn']],
      paras:['A major basin is too large to plan with. Level 5 of HydroBASINS breaks Nigeria into 53 sub-basins, each draining to its own outlet, which is nearer the scale of a reservoir, an irrigation scheme or a flood-risk assessment.',
        'The sub-basins are tinted in eight alternating colours only to separate neighbours; the colours carry no value. Thick outlines show the five level 3 basins they nest inside, and rivers of order 3 to 5 show how each one is drained.',
        'Both basin levels and the river network come from WWF HydroSHEDS, processed and clipped in Google Earth Engine.'] },
    { file:'MG02_Map4_Relief_Relief', dir:'basins', title:'Relief of Nigeria', kind:'Terrain · Relief',
      alt:'Shaded relief map of Nigeria coloured from green lowlands to brown highlands, with the largest rivers',
      lede:'The high ground sits in the Jos Plateau and along the Cameroon border, and the rivers follow that shape.',
      stats:[['327 m','mean elevation across the study area'],['2,400 m','highest ground, in the Cameroon border highlands'],['240 m','DEM cells, averaged from 30 m']],
      paras:['Relief explains the river map. The Jos Plateau in the centre and the highlands along the Cameroon border, including the Mambilla Plateau, shed water in every direction, while the Niger and Benue occupy broad, low valleys that meet at Lokoja.',
        'Elevation comes from the Copernicus GLO-30 DEM. The shading is lit from the north-west and its heights are exaggerated, so landforms show at national scale. Colours run from green lowlands through tan to brown and white on the highest ground.',
        'Mean elevation is 327 m. The highest ground, about 2,400 m, sits on the Cameroon border.'] },
    { file:'MG02_Map4_Relief_3D', dir:'basins', title:'Relief of Nigeria in 3D', kind:'Terrain · 3D',
      alt:'3D map of Nigeria built from hexagons whose height and colour show mean elevation, with the Jos and Mambilla Plateaus standing highest',
      lede:'Nigeria as a block model: the Jos and Mambilla Plateaus rise sharply above the Niger and Benue valleys.',
      stats:[['9,095','hexagons of 100 km² each'],['1,698 m','mean elevation of the highest hexagon'],['59×','height exaggeration']],
      paras:['The same elevation data, rebuilt so that height is height. Nigeria is divided into 9,095 hexagons of 100 km², each raised to its mean elevation.',
        'The view is tilted 40° from vertical with a low sun in the north-west, so the shadows show how abruptly the plateaus rise. The Mambilla Plateau, on the Cameroon border, holds the highest hexagon at 1,698 m.',
        'Heights are stretched about 59 times. Without that, a country about 1,300 km across would look almost flat.'] }
  ]
}, {
  slug: 'sahel-greening-or-browning',
  place: 'Northern Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-3', year: '2026', kind: 'Vegetation & climate',
  title: 'Sahel Greening or Browning, 2001\u2060–\u20602025',
  summary: 'Twenty-five rainy seasons of satellite greenness across ten northern states: where the land is greening, where it is browning, and where the change is statistically real. Five maps from one analysis.',
  intro: 'Five maps built from one analysis of MODIS NDVI, 2001–2025. The first shows how fast greenness changed per decade; the second keeps only the trends that pass a significance test; the third gives the long-term baseline; the fourth and fifth roll the result up to states and Local Government Areas. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: 10 northern states, Sokoto to Borno', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'MODIS NDVI', 'FAO GAUL'],
  data: 'Data: NASA MODIS MOD13Q1 v061 (250 m, 16-day NDVI), FAO GAUL 2015 boundaries; relief from Copernicus DEM GLO-30. Processed in Google Earth Engine.',
  maps: [
    { file:'MG03_Map1_NDVITrend_Relief', dir:'sahel', title:'Is the Sahel Greening or Browning?', kind:'Vegetation trend · Relief',
      alt:'Map of northern Nigeria coloured from brown (browning) to teal (greening) by NDVI change per decade, 2001–2025, over faint relief',
      lede:'Across the ten northern states, growing-season greenness rose by an average of +0.012 NDVI per decade, but the gain is far from even.',
      stats:[['+0.012','mean NDVI change per decade'],['+0.030','fastest greening: Borno and Katsina'],['−0.020','steepest decline: Gombe']],
      paras:['The Sahel has been greening since the droughts of the 1970s and 80s, but the recovery is patchy. This map shows how fast July–October greenness changed at every 250 m pixel between 2001 and 2025, so the far north and the southern edge of the study area can be compared directly.',
        'I built a mean growing-season NDVI for each of the 25 years from MODIS MOD13Q1 in Google Earth Engine, keeping only good-quality observations. The trend at each pixel is Sen’s slope, a robust estimate that ignores outlier years, multiplied by ten to give change per decade. Pixels with fewer than 20 valid years are left out. The page is drawn at 1 km over faint relief.',
        'The pattern splits north and south. Borno, Katsina and Zamfara greened fastest, at about +0.03 per decade, while Gombe, Kebbi and Bauchi on the southern margin are the only states with a net decline.'] },
    { file:'MG03_Map2_TrendClass_Relief', dir:'more', title:'Where the Change Is Statistically Real', kind:'Vegetation trend · Relief',
      alt:'Map of northern Nigeria with significant greening in green, significant browning in brown and no significant trend in grey, over raised relief',
      lede:'Only pixels whose trend passes a Mann-Kendall test are coloured: 38.2% of the area greened significantly and 16.4% browned.',
      stats:[['38.2%','of the area greened significantly'],['16.4%','browned significantly'],['64.9%','of Katsina greened, the highest share']],
      paras:['A trend line can be drawn through any noisy series, so the first map on its own can overstate change. This map keeps only the pixels where the 25-year trend is unlikely to be chance.',
        'Significance comes from the Mann-Kendall test at p < 0.05, run on the same yearly NDVI values in Google Earth Engine. Each pixel is then classed as significant greening, significant browning or no significant trend.',
        'More than a third of the study area is significantly greener than in 2001. Browning clusters in the south: Kebbi (39.6% of its area), Gombe (39.3%) and Bauchi (33.7%).'] },
    { file:'MG03_Map3_MeanNDVI_Relief', dir:'sahel', title:'The Baseline: How Green Is the North in the Rains?', kind:'Vegetation baseline · Relief',
      alt:'Map of mean July–October NDVI across northern Nigeria, from tan in the far north to dark green in the south, over raised relief',
      lede:'Average rainy-season greenness falls steadily from the savanna in the south to the Sahel edge in the far north.',
      stats:[['0.50','mean July–October NDVI'],['25','growing seasons averaged'],['250 m','MODIS resolution']],
      paras:['Trend maps need a baseline. A change of +0.03 NDVI means much more on sparse Sahelian grassland than in the denser savanna of Bauchi or southern Kebbi.',
        'This is the average of the 25 yearly July–October means from MODIS MOD13Q1, the same inputs as the trend maps. Across the study area the mean is 0.50.',
        'The gradient follows rainfall: greenness is highest in the south of Bauchi, Gombe and Kebbi and lowest along the Niger border, where the growing season is shortest.'] },
    { file:'MG03_Map4_StateScorecard_3D', dir:'more', title:'State Scorecard: Who Is Greening, Who Is Browning?', kind:'State summary · 3D',
      alt:'3D map of ten northern Nigerian states, teal where greenness rose and brown where it fell, taller for bigger change, with a bar chart of each state’s greening and browning share',
      lede:'Seven of the ten states have a net greening trend; Bauchi, Kebbi and Gombe are the exceptions.',
      stats:[['7 of 10','states with a net greening trend'],['39.6%','of Kebbi browned, the highest share'],['2.9%','of Katsina browned, the lowest']],
      paras:['Decisions about land and agriculture are made by states, so this map rolls the pixel results up to state level.',
        'Each state is coloured by its mean NDVI change per decade, and its height shows the size of that change. The bar chart shows the share of each state with significant greening and significant browning, both calculated from the 250 m results with zonal statistics.',
        'Katsina stands out: 64.9% of it greened significantly and only 2.9% browned. Kebbi, Gombe and Bauchi are the only states where browning covers a third or more of the land.'] },
    { file:'MG03_Map5_LGABalance_3D', dir:'sahel', title:'Local Hotspots: The Greening Balance by LGA', kind:'LGA summary · 3D',
      alt:'3D map of 239 Local Government Areas in northern Nigeria, brown for net browning and teal for net greening, taller where the balance is stronger',
      lede:'Across 239 LGAs, the strongest net greening is in Kankara (Katsina) and the strongest net browning is in central Kano city.',
      stats:[['239','LGAs scored'],['+91','Kankara (Katsina), strongest net greening'],['−87','Kano Municipal, strongest net browning']],
      paras:['States hide local contrasts. This map scores every Local Government Area by its net greening balance: the share of its area that greened significantly minus the share that browned. Height shows how strong the balance is; colour shows its direction.',
        'The most positive LGAs are Kankara, Gumel, Kaura Namoda, Abadam and Tsafe, at +88 to +91 points. At the other end, Kano Municipal, Tarauni and Fagge are all in central Kano, where the decline most likely reflects the city spreading over vegetation rather than drought.',
        'Yauri and Sakaba in southern Kebbi complete the five most-browned LGAs, part of the band of browning along the southern edge of the study area.'] }
  ]
}, {
  slug: 'the-fire-belt-of-nigeria',
  place: 'Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-4', year: '2026', kind: 'Fire & land',
  title: 'The Fire Belt of Nigeria, 2001\u2060–\u20602025',
  summary: 'Where and when Nigeria burns: twenty-five years of satellite-detected burned area, from the savanna fire belt to the yearly trend. Four maps from one analysis.',
  intro: 'Four maps built from one analysis of MODIS burned area, 2001–2025. The first shows how often each place burned; the second shows the month it usually burns; the third rolls the result up to states; the fourth charts burned area year by year. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Nigeria (36 states + FCT)', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'MODIS MCD64A1', 'FAO GAUL'],
  data: 'Data: NASA LP DAAC MODIS MCD64A1 v6.1 monthly burned area (500 m), FAO GAUL 2015 boundaries; relief from Copernicus DEM GLO-30. Processed in Google Earth Engine.',
  maps: [
    { file:'MG04_Map1_BurnFrequency_3D', dir:'fire', title:'The Fire Belt of Nigeria', kind:'Burn frequency · 3D',
      alt:'3D map of Nigeria in hexagons, taller and redder where land burned in more years between 2001 and 2025',
      lede:'Fire returns year after year across a broad savanna belt: Nigeria averaged 78,728 km² of burned land a year from 2001 to 2025.',
      stats:[['78,728 km²','burned per year on average'],['25 years','of MODIS burned-area records'],['100 km²','hexagons, averaged from 500 m pixels']],
      paras:['Every dry season, fire sweeps across Nigeria’s savanna as farmers clear fields and old grass and herders burn for fresh grazing. This map counts how many of the 25 years from 2001 to 2025 each 500 m pixel burned at least once, so the places where fire is routine stand out from those where it is rare.',
        'I used the MODIS MCD64A1 v6.1 monthly burned-area product in Google Earth Engine. A pixel counts as burned in a year if any month records a burn date; the 25 yearly results are then added together. The map averages those totals over 100 km² hexagons, counting land that never burned as zero.',
        'The belt runs across the Guinea and Sudan savanna, from Kwara and Niger in the west to Borno and Taraba in the east. Densely farmed Kano, Katsina and Jigawa, and the humid coastal south, burn least.'] },
    { file:'MG04_Map2_PeakBurnMonth_Relief', dir:'fire', title:'When Nigeria Burns', kind:'Fire season · Relief',
      alt:'Map of Nigeria coloured by the calendar month in which each pixel most often burned, with January in dark red',
      lede:'Burning peaks in January on half of all burned land; December to February together account for 81.6%.',
      stats:[['50.7%','of burned land peaks in January'],['81.6%','peaks December–February'],['Oct–Nov','earliest peak, in the far northeast']],
      paras:['Knowing when land burns matters as much as where: it decides when farmers, fire crews and air-quality warnings need to be ready. This map shows the calendar month in which each pixel most often burned over the 25 years.',
        'For every monthly MODIS image with a burn, I recorded the month, then took the most common month at each pixel (the mode) in Google Earth Engine. Dry-season months, October to March, are drawn in warm colours; the rainy-season months, which see almost no fire, in greys and blues.',
        'Burning follows the harmattan dry season. The far northeast peaks earliest, in October and November; across most of the country the peak falls between December and February.'] },
    { file:'MG04_Map3_StatePercentBurned_3D', dir:'fire', title:'Which States Burn Most', kind:'State summary · 3D',
      alt:'3D map of Nigeria’s states, each raised by the average share of its area burned a year and labelled with the percentage',
      lede:'Niger State loses the largest share of its land to fire: 19.1% of its area burns in an average year.',
      stats:[['19.1%','of Niger State burned per year'],['13,552 km²','burned per year in Niger State'],['0.1%','burned per year in Bayelsa and Jigawa']],
      paras:['Fire management is organised by state, so this map rolls the 500 m results up to the 36 states and the Federal Capital Territory.',
        'For each state I added up the burned area in every year from 2001 to 2025 in Google Earth Engine, took the yearly average and divided it by the state’s area. Height, colour and labels all show that share.',
        'Niger (19.1%), Benue (16.0%), Borno (13.7%), Enugu (13.6%) and Taraba (13.4%) burn the largest shares. Coastal and densely farmed states burn least: Bayelsa and Jigawa each lose about 0.1% of their land a year.'] },
    { file:'MG04_Map4_BurnedAreaTrend', title:'Is Nigeria Burning Less?', kind:'National trend',
      alt:'Bar chart of Nigeria’s burned area for each year from 2001 to 2025, beside a bar chart of the ten states with the most burned land',
      lede:'Burned area fell by about a third, from 105,283 km² a year in 2001–2007 to 67,295 km² a year in 2009–2025.',
      stats:[['131,526 km²','peak year, 2005'],['55,294 km²','lowest year, 2014'],['61,603 km²','burned in 2025']],
      paras:['This chart page puts the 25 years side by side: Nigeria’s burned area for each year, and the ten states with the most land burned on average.',
        'Yearly totals are the burned pixels multiplied by pixel area and summed over Nigeria in Google Earth Engine. The dashed line marks the 25-year average of 78,728 km².',
        'Burning was highest in the early 2000s, peaking in 2005, and has stayed lower since 2009. Niger, Borno and Taraba burn the most land in absolute terms, each more than 8,000 km² a year.'] }
  ]
}, {
  slug: 'rainfall-gradient-and-anomaly',
  place: 'Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-5', year: '2026', kind: 'Climate & water',
  title: 'Rainfall Gradient and Anomaly',
  summary: 'How rainfall falls from the Niger Delta coast to the Sahel, and how 2025 compared with the 1991–2020 normal. Four maps from daily satellite rainfall.',
  intro: 'Four maps built from CHIRPS daily rainfall. The first shows the 1991–2020 normal; the second the 2025 total on the same colour scale; the third how far 2025 departed from normal at every pixel; the fourth rolls that up to states. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Nigeria (36 states + FCT)', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'CHIRPS', 'FAO GAUL'],
  data: 'Data: UCSB Climate Hazards Center CHIRPS v2.0 daily rainfall (0.05°), FAO GAUL 2015 boundaries; relief from Copernicus DEM GLO-30. Processed in Google Earth Engine.',
  maps: [
    { file:'MG05_Map1_RainfallClimatology_Relief', dir:'rainfall', title:'Nigeria’s Rainfall Gradient', kind:'Rainfall normal · Relief',
      alt:'Map of Nigeria’s average yearly rainfall for 1991–2020, from dark blue on the coast to pale blue in the far north, over raised relief',
      lede:'Rainfall drops nearly sixfold from the coast to the far northeast: 3,135 mm a year in Bayelsa, 554 mm in Yobe.',
      stats:[['1,233 mm','Nigeria average a year, 1991–2020'],['3,135 mm','Bayelsa, the wettest state'],['554 mm','Yobe, the driest state']],
      paras:['Rainfall is the strongest pattern in Nigeria’s geography: it marks the change from forest to savanna to Sahel, and decides what can be farmed where. This map shows the 1991–2020 normal, the standard 30-year climate baseline.',
        'I added up CHIRPS daily rainfall into a total for each year from 1991 to 2020 in Google Earth Engine, then averaged the 30 totals. CHIRPS blends satellite estimates with rain-gauge records at about 5.5 km resolution, smoothed here for display only.',
        'Totals fall steadily from more than 3,000 mm on the Niger Delta coast to under 600 mm in the far northeast.'] },
    { file:'MG05_Map2_Rainfall2025_Relief', dir:'rainfall', title:'Rainfall in 2025', kind:'Rainfall total · Relief',
      alt:'Map of Nigeria’s total rainfall in 2025, on the same blue colour scale as the 1991–2020 normal, over raised relief',
      lede:'Nigeria averaged 1,197 mm of rain in 2025, about 2.9% below the 1991–2020 normal.',
      stats:[['1,197 mm','Nigeria average, 2025'],['−2.9%','against the 1991–2020 normal'],['365','daily images in 2025']],
      paras:['This map uses exactly the same colours and classes as the normal, so the two can be compared side by side.',
        'The 2025 total is the sum of all 365 daily CHIRPS images for the year; I checked that the year was complete before using it.',
        'At a glance the two maps look alike, because the coast-to-Sahel gradient dominates any single year. The differences show up clearly on the next map.'] },
    { file:'MG05_Map3_RainfallAnomaly_3D', dir:'rainfall', title:'A Wet North, a Dry South', kind:'Rainfall anomaly · 3D',
      alt:'3D map of Nigeria’s 2025 rainfall anomaly, teal hexagons where wetter than normal in the north and brown where drier in the south, taller for bigger differences',
      lede:'In 2025 the Sahel states were wetter than normal, while much of the south and the Middle Belt was drier.',
      stats:[['+21%','Yobe, the largest gain'],['−15%','Imo, the largest shortfall'],['±5%','counted as near normal']],
      paras:['An anomaly map shows how one year compares with the long-term normal, which matters for harvests, water supply and flood risk.',
        'At each pixel, the anomaly is the 2025 total minus the 1991–2020 normal, divided by the normal, as a percentage. Browns are drier than normal, teals wetter, and white is within 5% of normal. Height shows the size of the difference in either direction, averaged over 100 km² hexagons.',
        'The country split north and south. Yobe (+21%), Jigawa (+16%) and Katsina (+16%) gained most; Imo (−15%), Anambra (−14%) and Delta (−13%) lost most. Gains in the dry north look large in percentage terms partly because their normal totals are small.'] },
    { file:'MG05_Map4_StateAnomaly_3D', dir:'more', title:'2025 Rainfall by State', kind:'State summary · 3D',
      alt:'3D map of Nigeria’s states by 2025 rainfall anomaly, teal where wetter and brown where drier than normal, taller for bigger differences',
      lede:'7 northern states were at least 10% wetter than normal in 2025; 9 states, mostly in the south and Middle Belt, were at least 10% drier.',
      stats:[['7','states at least 10% wetter'],['9','states at least 10% drier'],['37','states and FCT labelled']],
      paras:['Rainfall planning happens state by state, so this map rolls the result up to the 36 states and the Federal Capital Territory, each labelled with its anomaly. Height shows the size of the difference, wetter or drier.',
        'For each state I averaged the 1991–2020 normal and the 2025 total across its area in Google Earth Engine, then compared the two, so each state’s percentage matches its two rainfall figures in the results table.',
        'Every state at least 10% wetter is in the north: Yobe, Jigawa, Katsina, Sokoto, Borno, Bauchi and Kano. The drier group runs from Niger, Kwara and Kogi to Edo, Delta, Anambra, Enugu, Imo and Bayelsa.'] }
  ]
}, {
  slug: 'where-nigerias-forests-fell',
  place: 'Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-6', year: '2025', kind: 'Forests & land',
  title: 'Where Nigeria’s Forests Fell, 2001\u2060–\u20602024',
  summary: 'How much of Nigeria’s forest has been cleared since 2000, which states lost most, and when. Five maps from 24 years of Landsat-based forest loss.',
  intro: 'Five maps built from one analysis of the Hansen/UMD Global Forest Change data. The first three compare states: the share of forest lost, the area lost and the year each lost most. The last two zoom in on Cross River, Ondo and Edo at 30 m. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Nigeria (36 states + FCT); focus on Cross River, Ondo and Edo', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'Hansen GFC v1.12', 'FAO GAUL'],
  data: 'Data: Hansen/UMD Global Forest Change v1.12 (30 m, 2001–2024), FAO GAUL 2015 boundaries; relief from Copernicus DEM GLO-30. Processed in Google Earth Engine.',
  maps: [
    { file:'MG06_Map1_PercentLost_3D', dir:'more', title:'Where Nigeria’s Forests Fell', kind:'Share lost · 3D',
      alt:'3D map of Nigeria’s states raised by the share of their year-2000 forest lost by 2024, from pale yellow to dark red, with northern states flat and grey',
      lede:'Nigeria lost 14,387 km² of forest from 2001 to 2024, 14.3% of the forest it had in 2000.',
      stats:[['14,387 km²','forest lost, 2001–2024'],['14.3%','of year-2000 forest'],['32.6%','lost in Edo']],
      paras:['Forest loss is one of the clearest signs of how land use is changing in Nigeria, and it is reported state by state. This map shows what share of each state’s year-2000 forest had been cleared by 2024.',
        'Forest is land with at least 30% tree cover in 2000 in the Hansen/UMD Global Forest Change data; loss is any 30 m forest pixel flagged as cleared. I summed forest and loss area per state in Google Earth Engine. Twelve northern states had under 100 km² of forest, so their percentages are not meaningful and they are left flat and grey.',
        'Edo lost 32.6% of its forest, the most of any state with large forests. Kwara, Kogi and the FCT also lost around a third of their smaller forest areas. Niger State stands tallest at 71%, but of a much smaller forest.'] },
    { file:'MG06_Map2_AreaLost_3D', dir:'forests', title:'How Much Forest Each State Lost', kind:'Area lost · 3D',
      alt:'3D map of Nigeria’s states raised by square kilometres of forest lost, tallest and darkest in Edo',
      lede:'Edo lost 3,400 km² of forest, more than twice as much as any other state.',
      stats:[['3,400 km²','lost in Edo'],['1,643 km²','lost in Taraba'],['62%','of national loss in five states']],
      paras:['A percentage can hide scale: a small forest can lose a large share without much land changing. This map shows the area cleared, in square kilometres.',
        'The figures are the same 30 m loss pixels summed per state, classed so that the states driving the national total stand out. Labels mark every state that lost 250 km² or more.',
        'Edo (3,400 km²), Taraba (1,643 km²), Cross River (1,419 km²), Ondo (1,379 km²) and Ogun (1,109 km²) together account for 62% of Nigeria’s loss.'] },
    { file:'MG06_Map3_PeakYear_3D', dir:'more', title:'When Each State’s Forest Fell Fastest', kind:'Peak year · 3D',
      alt:'3D map of Nigeria’s states coloured by the year in which each lost the most forest and raised by how much was cleared in that year',
      lede:'18 of the 25 states with meaningful forest lost the most in a single year after 2016.',
      stats:[['2017','worst year nationally'],['1,711 km²','cleared in 2017'],['13','states peaking in 2017']],
      paras:['Knowing when clearing peaked helps separate a long, slow decline from a recent surge.',
        'For each state I took the loss-year column with the largest area, using the yearly breakdown exported from Google Earth Engine. Colour shows the year; height shows how much was cleared in it, from almost nothing to 378 km² in Edo in 2017.',
        'Thirteen states across the south-west and south peaked in 2017, the worst year nationally. Taraba and the FCT peaked in 2024, a sign that clearing there is still rising.'] },
    { file:'MG06_Map4_ForestRemaining_Relief', dir:'forests', title:'The Forests That Remain', kind:'Focus states · Relief',
      alt:'Map of Cross River, Ondo and Edo showing year-2000 forest still standing in green and forest cleared since in red, over raised relief',
      lede:'Cross River, Ondo and Edo held a third of Nigeria’s forest in 2000 and account for 43% of its loss.',
      stats:[['33,348 km²','forest in 2000, three states'],['81.4%','still standing in 2024'],['88.7%','still standing in Cross River']],
      paras:['These three southern states hold Nigeria’s largest remaining lowland rainforests, including the forest reserves of Ondo and Edo and the Cross River National Park.',
        'The map shows every 30 m year-2000 forest pixel as either still standing or cleared by 2024, drawn on a 220 m display grid over raised relief.',
        'Edo’s forest has been broken up across most of the state, while Cross River keeps a large, unbroken block in the east: 11,190 km² still stand there.'] },
    { file:'MG06_Map5_LossYear_Relief', dir:'forests', title:'When the Forest Fell', kind:'Loss year · Relief',
      alt:'Map of Cross River, Ondo and Edo with cleared forest coloured by year of loss from yellow (2001) to dark purple (2024), over raised relief',
      lede:'56% of the clearing in Cross River, Ondo and Edo happened after 2016.',
      stats:[['56%','of focus-state loss after 2016'],['706 km²','cleared in 2017 alone'],['30 m','Landsat pixels']],
      paras:['Mapping the year of loss shows whether clearing is old and settled or still moving.',
        'Each cleared pixel takes the colour of its loss year, grouped into four-year bands; forest still standing is pale green.',
        'Early clearing (light colours) is scattered; much of the recent clearing (dark colours) sits in central Edo and along the western edge of Cross River’s forest.'] }
  ]
}, {
  slug: 'how-nigerias-cities-grew',
  place: 'Abuja, Kano, Port Harcourt and Onitsha', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-7', year: '2025', kind: 'Cities & settlement',
  title: 'How Nigeria’s Cities Grew, 1975\u2060–\u20602030',
  summary: 'When each part of Abuja, Kano, Port Harcourt and Onitsha first became built up, from 1975 to GHSL’s 2030 projection. Five maps from one analysis.',
  intro: 'Five maps built from the Global Human Settlement Layer. The first shows the four cities side by side; the next four give each city its own page. Height shows how much of each hexagon is built; colour shows the five-year epoch in which most of it was first built. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: 30 km around the centres of Abuja, Kano, Port Harcourt and Onitsha', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'JRC GHSL', 'FAO GAUL'],
  data: 'Data: European Commission JRC GHSL P2023A GHS-BUILT-S (100 m, 1975–2030), FAO GAUL 2015 boundaries. Processed in Google Earth Engine.',
  maps: [
    { file:'MG07_Map1_FourCities_3D', dir:'cities', title:'How Nigeria’s Cities Grew', kind:'Four cities · 3D',
      alt:'Four 3D maps of Abuja, Kano, Port Harcourt and Onitsha as hexagon towers, taller where more is built and coloured by when it was first built, dark purple for 1975 to pale yellow for 2020',
      lede:'Abuja’s built-up land grew about tenfold between 1975 and 2020; Kano grew 3.5×, Port Harcourt 2.9× and Onitsha 2.1×.',
      stats:[['10.3×','Abuja’s growth, 1975–2020'],['629 km²','built within 30 km of Onitsha, 2020'],['0.36 km²','hexagons, from 100 m cells']],
      paras:['Nigeria’s cities have grown in very different ways: a planned capital, an ancient trading city, an oil city and a commercial river port. This page puts all four on the same scale.',
        'I used the GHSL built-up surface layer, which gives the built area in each 100 m cell every five years. A cell counts as built once it holds at least 1,000 m² (10%) of built surface, and the first epoch in which that happens is its age. The cells are grouped into hexagons: height is the share built by 2030, including the projection, and colour is the age most of its cells share.',
        'Dark purple marks old cores; orange and yellow mark growth since 2000; blue marks GHSL’s modelled growth for 2025 and 2030.'] },
    { file:'MG07_Map2_Abuja_3D', dir:'cities', title:'Abuja: A Capital Built in a Generation', kind:'Abuja · 3D',
      alt:'3D map of built-up land within 30 km of central Abuja as hexagon towers, mostly orange and yellow for growth after 2000',
      lede:'Abuja grew from 47 km² of built-up land in 1975 to 478 km² in 2020; 63% of it is newer than 2000.',
      stats:[['478 km²','built in 2020'],['+99 km²','added 2000–2005'],['512 km²','modelled for 2030']],
      paras:['Abuja was chosen as Nigeria’s new capital in 1976 and became the seat of government in 1991, so almost all of it is recent.',
        'The map groups the 100 m cells within 30 km of the centre into 0.25 km² hexagons. Height is the share of the hexagon built by 2030, including the projection; colour is when most of it was first built.',
        'The fastest growth came in 2000–2005, when 99 km² was added. Growth has spread west and south-west of the city centre, and east across the FCT boundary into Nasarawa.'] },
    { file:'MG07_Map3_Kano_3D', dir:'cities', title:'Kano: The Old City Spreads Out', kind:'Kano · 3D',
      alt:'3D map of built-up land within 30 km of central Kano, with a large dark purple old core ringed by later growth',
      lede:'Kano’s built-up land grew from 134 km² in 1975 to 470 km² in 2020.',
      stats:[['470 km²','built in 2020'],['3.5×','growth, 1975–2020'],['514 km²','modelled for 2030']],
      paras:['Kano is one of the oldest cities in West Africa, so a large share of its built land was already there in 1975.',
        'Same method as the other city pages: height is how much of each 0.25 km² hexagon is built, colour is when most of it was first built.',
        'Growth has been steady rather than explosive, ringing the old city and filling in the many villages scattered across the surrounding farmland.'] },
    { file:'MG07_Map4_PortHarcourt_3D', dir:'cities', title:'Port Harcourt: Growth Between the Creeks', kind:'Port Harcourt · 3D',
      alt:'3D map of built-up land within 30 km of central Port Harcourt, with growth running north and east away from the creeks',
      lede:'Port Harcourt’s built-up land grew from 138 km² in 1975 to 402 km² in 2020.',
      stats:[['402 km²','built in 2020'],['2.9×','growth, 1975–2020'],['415 km²','modelled for 2030']],
      paras:['Port Harcourt sits on the edge of the Niger Delta’s creeks and mangroves, which limit where the city can spread.',
        'Same method: height is how much of each 0.25 km² hexagon is built, colour is when most of it was first built.',
        'The city has grown north and east on drier land, while the creeks to the south stay largely unbuilt.'] },
    { file:'MG07_Map5_Onitsha_3D', dir:'cities', title:'Onitsha: A Ring of Towns Fills In', kind:'Onitsha · 3D',
      alt:'3D map of built-up land within 30 km of Onitsha, with dense early settlement east of the Niger and later growth to the west',
      lede:'The 30 km ring around Onitsha holds the most built land of the four cities: 629 km² in 2020.',
      stats:[['629 km²','built in 2020'],['306 km²','already built in 1975'],['648 km²','modelled for 2030']],
      paras:['Onitsha’s ring takes in the River Niger crossing and the dense towns of Anambra, including Nnewi.',
        'Same method: height is how much of each 0.25 km² hexagon is built, colour is when most of it was first built.',
        'Much of the land east of the river was already built by 1975, so growth since has been gradual. Newer growth fills the gaps between towns and spreads west of the Niger into Delta State.'] }
  ]
}, {
  slug: 'nigeria-at-10-m',
  place: 'Nigeria', locator: '/gallery/img/locator_africa.svg', locAlt: 'Locator map of Africa with Nigeria highlighted',
  set: 'G1-8', year: '2026', kind: 'Land cover',
  title: 'Nigeria at 10 m: Land Cover',
  summary: 'What covers Nigeria’s land in 2021, from the national picture down to Port Harcourt at full 10 m resolution. Four maps from ESA WorldCover.',
  intro: 'Four maps built from ESA WorldCover 2021. The first shows all of Nigeria over raised relief; the second gives Port Harcourt its own page; the last two roll the classes up to states. Use the arrows or the thumbnails below to move through them.',
  area: 'Study area: Nigeria (36 states + FCT); 40 × 40 km window around Port Harcourt', role: 'Cartographer & analyst',
  tools: ['Google Earth Engine', 'ArcGIS Pro', 'Python', 'ESA WorldCover', 'FAO GAUL'],
  data: 'Data: ESA WorldCover v200 (2021, 10 m), FAO GAUL 2015 boundaries; relief from Copernicus DEM GLO-30. Processed in Google Earth Engine.',
  maps: [
    { file:'MG08_Map1_NationalLandCover_Relief', dir:'land', title:'Nigeria’s Land Cover in Relief', kind:'National land cover · Relief',
      alt:'Land-cover map of Nigeria with pink cropland across the north, and green tree cover in the south, over raised relief',
      lede:'Cropland covers 35.2% of Nigeria, grassland 23.2% and tree cover 21.6%; built-up land is 1.7%.',
      stats:[['35.2%','cropland'],['21.6%','tree cover'],['1.7%','built-up']],
      paras:['A land-cover map is the starting point for almost every question about land in Nigeria, from farming to flooding to forests.',
        'ESA WorldCover classifies every 10 m pixel into one of eleven classes, using Sentinel-1 radar and Sentinel-2 imagery from 2021. I summed the area of each class in Google Earth Engine; the national view is drawn from a downsampled copy for print.',
        'The country splits into a farmed north, a grassy north-east and a tree-covered south, with mangroves along the Niger Delta coast.'] },
    { file:'MG08_Map2_PortHarcourt10m_3D', dir:'cities', title:'Port Harcourt at 10 m', kind:'City close-up · 3D',
      alt:'3D land-cover map of a 40 by 40 km window around Port Harcourt, with red towers where land is built up, green tree cover, and flat mangroves and creeks to the south',
      lede:'Around Port Harcourt, mangroves (397 km²) and tree cover (441 km²) still outweigh built-up land (326 km²).',
      stats:[['326 km²','built-up'],['397 km²','mangroves'],['10 m','pixels']],
      paras:['The 10 m land-cover data shows how tightly the city is packed against its creeks and mangroves.',
        'The 40 × 40 km window is divided into 0.1 km² hexagons. Colour is the largest land-cover class in each; height is the share that is built-up. The class areas come from the original 10 m pixels.',
        'The built-up core spreads north and east, away from the tidal creeks; mangroves line the channels to the south.'] },
    { file:'MG08_Map3_MainClassByState_3D', dir:'cities', title:'Each State’s Main Land Cover', kind:'State summary · 3D',
      alt:'3D map of Nigeria’s states coloured by their largest land-cover class and raised by its share: green tree cover in the south, pink cropland in the north and yellow grassland in Borno and Yobe',
      lede:'Tree cover is the largest class in 19 states, mostly in the south; cropland in 15, mostly in the north.',
      stats:[['19','states led by tree cover'],['15','led by cropland'],['83%','tree cover in Ondo']],
      paras:['Rolling the pixels up to states shows the broad character of each state at a glance.',
        'For each state I took the class with the largest area at native 10 m. Colour shows the class; height and labels show its share of the state.',
        'Ondo has the highest tree-cover share (83%) and Jigawa the highest cropland share (79%). Borno and Yobe are led by grassland, and Kwara by shrubland.'] },
    { file:'MG08_Map4_CroplandShare_3D', dir:'land', title:'Where Nigeria Farms', kind:'Cropland · 3D',
      alt:'3D map of Nigeria’s states raised by cropland share, tallest and darkest purple in Jigawa, Katsina and Kano and nearly flat across the south',
      lede:'Jigawa (79%), Katsina (73%) and Kano (71%) are the most farmed states; 15 states have under 10% cropland.',
      stats:[['319,601 km²','of cropland'],['79%','cropland in Jigawa'],['15','states under 10%']],
      paras:['Cropland is Nigeria’s largest land-cover class, and where it sits shapes food supply, fire and pressure on remaining forest.',
        'Each state’s cropland share is its WorldCover cropland area divided by its total area, both at 10 m.',
        'The densely farmed north-west stands out. In the forested south, farms under tree crops often map as tree cover, so cropland there is likely understated.'] }
  ]
}];

const $ = id => document.getElementById(id);
// maps with a dir are served from /gallery/relief/<dir>/; view() is the lighter on-page copy
const img = m => (m.dir ? '/gallery/relief/' + m.dir + '/' : '/gallery/img/') + m.file + '.png';
const view = m => m.dir ? '/gallery/relief/' + m.dir + '/' + m.file + '_web.jpg' : img(m);
const pdf = m => (m.dir ? '/gallery/relief/' + m.dir + '/' : '/gallery/pdf/') + m.file + '.pdf';
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const PIN = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#F26A1B" stroke-width="2.5" aria-hidden="true"><path d="M12 22s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>';

// project cards: one per project
PROJECTS.forEach((p, pi) => {
  const b = el('button', 'card'); b.type = 'button'; b.setAttribute('aria-label', 'Open project: ' + p.title);
  const f = el('div', 'frame'); const im = el('img'); im.src = view(p.maps[0]); im.alt = p.maps[0].alt; im.loading = 'lazy';
  const w = el('span', 'badge where'); w.innerHTML = PIN; w.append(p.place);
  const c = el('span', 'badge count', p.maps.length + ' maps');
  f.append(im, c, w);
  const tools = el('div', 'row'); p.tools.forEach(t => tools.append(el('span', 'pill', t)));
  b.append(f, el('span', 'meta', p.set + ' — ' + p.kind + ' · ' + p.year), el('h2', 'ttl', p.title), el('p', 'sum', p.summary), tools, el('span', 'see', 'See the project →'));
  b.addEventListener('click', () => openProject(pi, 0, b));
  $('grid').append(b);
});

const ov = $('ov'); let P = null, M = 0, lastFocus = null;
function openProject(pi, mi, from) {
  P = PROJECTS[pi]; if (from) lastFocus = from;
  $('pmeta').textContent = 'Map gallery · ' + P.set + ' · ' + P.maps.length + ' maps · ' + P.year;
  $('ptitle').textContent = P.title;
  $('pintro').textContent = P.intro;
  $('pdata').textContent = P.data;
  $('parea').textContent = P.area;
  $('ploc').src = P.locator; $('ploc').alt = P.locAlt;
  $('prole').textContent = P.role;
  $('pyear').textContent = P.year;
  const t = $('ptools'); t.innerHTML = ''; P.tools.forEach(x => t.append(el('span', 'pill', x)));
  $('allmaps').textContent = 'All ' + P.maps.length + ' maps in this project';
  ov.classList.add('on'); document.body.style.overflow = 'hidden';
  showMap(mi, true);
  $('close').focus();
}
function showMap(i, first) {
  const n = P.maps.length; M = (i + n) % n; const m = P.maps[M];
  $('mimg').src = view(m); $('mimg').alt = m.alt; $('full').href = img(m);
  $('step').textContent = 'Map ' + (M + 1) + ' of ' + n;
  $('mmeta').textContent = 'Map ' + String(M + 1).padStart(2, '0') + ' · ' + m.kind;
  $('mtitle').textContent = m.title; $('mlede').textContent = m.lede;
  const st = $('mstats'); st.innerHTML = '';
  m.stats.forEach(([v, l]) => { const c = el('div', 'chip'); c.append(el('b', null, v), el('span', null, l)); st.append(c); });
  const ps = $('mparas'); ps.innerHTML = ''; m.paras.forEach(x => ps.append(el('p', null, x)));
  const a = $('dlpng'); a.href = img(m); a.setAttribute('download', m.file + '.png');
  const d = $('dlpdf'); d.href = pdf(m); d.setAttribute('download', m.file + '.pdf');
  const pv = P.maps[(M - 1 + n) % n], nx = P.maps[(M + 1) % n];
  $('pprev').innerHTML = ''; $('pprev').append(el('small', null, '← Previous map'), el('span', null, pv.title));
  $('pnext').innerHTML = ''; $('pnext').append(el('small', null, 'Next map →'), el('span', null, nx.title));
  const s = $('strip'); s.innerHTML = ''; s.classList.toggle('n5', n === 5);
  P.maps.forEach((o, j) => {
    const b = el('button', 'thumb' + (j === M ? ' cur' : '')); b.type = 'button';
    b.setAttribute('aria-label', 'Show map ' + (j + 1) + ': ' + o.title); if (j === M) b.setAttribute('aria-current', 'true');
    const ti = el('img'); ti.src = view(o); ti.alt = ''; ti.loading = 'lazy';
    b.append(ti, el('span', null, (j + 1) + '. ' + o.title)); b.addEventListener('click', () => { showMap(j); scrollToViewer(); }); s.append(b);
  });
  history.replaceState(null, '', '#' + P.slug + (M ? '/' + (M + 1) : ''));
  if (first) ov.scrollTop = 0;
}
function scrollToViewer() { const v = document.querySelector('.viewer'); ov.scrollTo({ top: v.offsetTop - 20, behavior: 'smooth' }); }
function closeProject() {
  ov.classList.remove('on'); document.body.style.overflow = ''; P = null;
  history.replaceState(null, '', location.pathname);
  if (lastFocus) lastFocus.focus();
}
$('prev').addEventListener('click', () => showMap(M - 1));
$('next').addEventListener('click', () => showMap(M + 1));
$('pprev').addEventListener('click', () => { showMap(M - 1); scrollToViewer(); });
$('pnext').addEventListener('click', () => { showMap(M + 1); scrollToViewer(); });
$('close').addEventListener('click', closeProject);
ov.addEventListener('click', e => { if (e.target === ov) closeProject(); });
document.addEventListener('keydown', e => {
  if (!ov.classList.contains('on')) return;
  if (e.key === 'Escape') closeProject();
  else if (e.key === 'ArrowRight') showMap(M + 1);
  else if (e.key === 'ArrowLeft') showMap(M - 1);
});
// open from a shared link: #rivers-and-basins-of-nigeria or #rivers-and-basins-of-nigeria/3
const h = decodeURIComponent(location.hash.slice(1)).split('/');
const pi = PROJECTS.findIndex(p => p.slug === h[0]);
if (pi >= 0) openProject(pi, Math.max(0, (parseInt(h[1], 10) || 1) - 1));
