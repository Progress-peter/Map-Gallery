// =====================================================================
// MapGallery_02_Rivers — Rivers and basins of Nigeria
// Author: Progress Peter Akpan | GEE Map Gallery G1-2
// Exports -> Google Drive: GEE_MapGallery_02_Rivers
//   vectors -> subfolder MG02_Rivers_Vectors
//   rasters -> subfolder MG02_Rivers_Rasters
// CRS EPSG:4326, scale 90 m
// =====================================================================

var CRS = 'EPSG:4326';
var SCALE = 90;
var VEC_FOLDER = 'MG02_Rivers_Vectors';
var RAS_FOLDER = 'MG02_Rivers_Rasters';

// ---------------- Study area ----------------
var nigeria = ee.FeatureCollection('FAO/GAUL/2015/level0')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var states = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
// Simplify slightly (500 m) before the 20 km buffer to keep it fast
var aoi = nigeria.geometry().simplify(500).buffer(20000, 500);
print('Study area (Nigeria + 20 km) area, km2:',
      aoi.area(500).divide(1e6).round());

// Keep only parts of one geometry family (lines or polygons) after clipping,
// so every SHP has a single geometry type.
function keepParts(geom, family) {
  geom = ee.Geometry(geom);
  var parts = geom.geometries().map(function (g) {
    g = ee.Geometry(g);
    var t = g.type();
    var ok = (family === 'line')
      ? ee.List(['LineString', 'MultiLineString']).contains(t)
      : ee.List(['Polygon', 'MultiPolygon']).contains(t);
    return ee.Algorithms.If(ok, g, null);
  }, true);
  return ee.Algorithms.If(parts.size().gt(0),
    ee.FeatureCollection(parts.map(function (g) {
      return ee.Feature(ee.Geometry(g));
    })).geometry(10),
    null);
}

function clipToAoi(fc, family) {
  return fc.filterBounds(aoi).map(function (f) {
    var g = keepParts(f.geometry().intersection(aoi, ee.ErrorMargin(10)), family);
    return ee.Algorithms.If(g, f.setGeometry(g), null);
  }, true);
}

// ---------------- 1. Rivers ----------------
var riversAll = ee.FeatureCollection('WWF/HydroSHEDS/v1/FreeFlowingRivers');
var rivers = clipToAoi(
    riversAll.filterBounds(aoi).filter(ee.Filter.gte('UPLAND_SKM', 500)),
    'line')
  .select(['RIV_ORD', 'DIS_AV_CMS', 'UPLAND_SKM']);
print('Rivers (UPLAND_SKM >= 500) in study area — count:', rivers.size());
print('RIV_ORD range (min, max):',
      rivers.aggregate_min('RIV_ORD'), rivers.aggregate_max('RIV_ORD'));
print('Max DIS_AV_CMS (m3/s):', rivers.aggregate_max('DIS_AV_CMS'));

// ---------------- 2. Basins ----------------
var basinsL3 = clipToAoi(
    ee.FeatureCollection('WWF/HydroSHEDS/v1/Basins/hybas_3'), 'poly')
  .select(['HYBAS_ID', 'SUB_AREA', 'UP_AREA']);
var basinsL5 = clipToAoi(
    ee.FeatureCollection('WWF/HydroSHEDS/v1/Basins/hybas_5'), 'poly')
  .select(['HYBAS_ID', 'SUB_AREA', 'UP_AREA']);
print('Level 3 basins in study area — count:', basinsL3.size());
print('Level 5 basins in study area — count:', basinsL5.size());

// ---------------- 3. DEM + hillshade ----------------
var demCol = ee.ImageCollection('COPERNICUS/DEM/GLO30')
  .filterBounds(aoi).select('DEM');
var demProj = demCol.first().projection();
var dem = demCol.mosaic().setDefaultProjection(demProj).clip(aoi);
var hillshade = ee.Terrain.hillshade(dem, 315, 35).clip(aoi);

var demStats = dem.reduceRegion({
  reducer: ee.Reducer.minMax().combine(ee.Reducer.mean(), '', true),
  geometry: aoi, scale: 1000, maxPixels: 1e13, bestEffort: true
});
print('DEM stats (m, sampled at 1 km):', demStats);

// ---------------- Display ----------------
Map.centerObject(aoi, 6);
Map.setOptions('SATELLITE');
Map.addLayer(hillshade, {min: 0, max: 255}, 'Hillshade', true, 0.6);
Map.addLayer(dem, {min: 0, max: 1500,
  palette: ['1a9850', '91cf60', 'd9ef8b', 'fee08b', 'fc8d59', 'd73027', 'ffffff']},
  'DEM 90 m', true, 0.55);

var empty = ee.Image().byte();
Map.addLayer(empty.paint(basinsL5, 0, 1), {palette: ['ffd54f']},
  'Basins level 5', true);
Map.addLayer(empty.paint(basinsL3, 0, 3), {palette: ['ff6f00']},
  'Basins level 3', true);
Map.addLayer(empty.paint(states, 0, 1), {palette: ['bdbdbd']},
  'States (GAUL L1)', false);
Map.addLayer(empty.paint(nigeria, 0, 2), {palette: ['000000']},
  'Nigeria boundary', true);

// Rivers styled by order (lower RIV_ORD = larger river)
var ordColors = ee.List(['08306b', '08519c', '2171b5', '4292c6',
                         '6baed6', '9ecae1', 'c6dbef', 'deebf7']);
var ordWidths = ee.List([5, 4, 3, 2.5, 2, 1.5, 1, 1]);
var riversStyled = rivers.map(function (f) {
  var i = ee.Number(f.get('RIV_ORD')).subtract(1).max(0).min(7).int();
  return f.set('style', {color: ordColors.get(i), width: ordWidths.get(i)});
});
Map.addLayer(riversStyled.style({styleProperty: 'style'}),
  {}, 'Rivers (by RIV_ORD)', true);

// ---------------- Exports ----------------
Export.table.toDrive({
  collection: rivers, description: 'MG02_rivers',
  folder: VEC_FOLDER, fileNamePrefix: 'MG02_rivers', fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: basinsL3, description: 'MG02_basins_l3',
  folder: VEC_FOLDER, fileNamePrefix: 'MG02_basins_l3', fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: basinsL5, description: 'MG02_basins_l5',
  folder: VEC_FOLDER, fileNamePrefix: 'MG02_basins_l5', fileFormat: 'SHP'
});
Export.image.toDrive({
  image: dem.toFloat(), description: 'MG02_dem_90m',
  folder: RAS_FOLDER, fileNamePrefix: 'MG02_dem_90m',
  region: aoi, crs: CRS, scale: SCALE, maxPixels: 1e13,
  fileFormat: 'GeoTIFF'
});
Export.image.toDrive({
  image: hillshade.toByte(), description: 'MG02_hillshade_90m',
  folder: RAS_FOLDER, fileNamePrefix: 'MG02_hillshade_90m',
  region: aoi, crs: CRS, scale: SCALE, maxPixels: 1e13,
  fileFormat: 'GeoTIFF'
});
