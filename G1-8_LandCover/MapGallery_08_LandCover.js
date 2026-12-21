// MapGallery_08_LandCover — ESA WorldCover 2021 for Nigeria, 30 m national + 10 m Port Harcourt inset
var FOLDER = 'GEE_MapGallery_08_LandCover';
var nga = ee.FeatureCollection('FAO/GAUL/2015/level0').filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var states = ee.FeatureCollection('FAO/GAUL/2015/level1').filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var ngaGeom = nga.geometry();

var wc = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map');

var CODES = [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100];
var NAMES = ['Tree cover', 'Shrubland', 'Grassland', 'Cropland', 'Built-up', 'Bare/sparse', 'Snow/ice',
  'Water', 'Herbaceous wetland', 'Mangroves', 'Moss/lichen'];
var COLS = ['#006400', '#ffbb22', '#ffff4c', '#f096ff', '#fa0000', '#b4b4b4', '#f0f0f0',
  '#0064c8', '#0096a0', '#00cf75', '#fae6a0'];

// 1. National 30 m (mode of 10 m), EPSG:4326
var national30 = wc.reduceResolution({reducer: ee.Reducer.mode(), maxPixels: 1024})
  .reproject({crs: 'EPSG:4326', scale: 30}).clip(nga).toByte().rename('landcover');
// 2. Inset 40 x 40 km at 10 m, EPSG:32632
var inset = ee.Geometry.Point([7.0498, 4.8156]).transform('EPSG:32632', 1).buffer(20000, 1).bounds(1, 'EPSG:32632');
var inset10 = wc.clip(inset).toByte().rename('landcover');

// 3. Class area per state and nationally (km2, at native 10 m)
var areaImg = ee.Image.pixelArea().divide(1e6).addBands(wc);
var grouped = ee.Reducer.sum().group({groupField: 1, groupName: 'class'});
var KEYS = CODES.map(function (c) { return 'c' + c; });
var ZEROS = CODES.map(function () { return 0; });
function groupsToDict(groups) {
  return ee.Dictionary(ee.List(groups).iterate(function (g, acc) {
    g = ee.Dictionary(g);
    return ee.Dictionary(acc).set(ee.String('c').cat(ee.Number(g.get('class')).format('%d')), g.get('sum'));
  }, ee.Dictionary.fromLists(KEYS, ZEROS)));
}
var byState = areaImg.reduceRegions({collection: states.select(['ADM1_NAME']), reducer: grouped, scale: 10, tileScale: 16})
  .map(function (f) {
    var d = groupsToDict(f.get('groups'));
    return ee.Feature(null, d).set('ADM1_NAME', f.get('ADM1_NAME'));
  });
var natDict = groupsToDict(areaImg.reduceRegion({reducer: grouped, geometry: ngaGeom, scale: 10,
  maxPixels: 1e13, tileScale: 16}).get('groups'));
var natTotal = ee.Number(natDict.values().reduce(ee.Reducer.sum()));
var national = ee.FeatureCollection(CODES.map(function (c, i) {
  var a = ee.Number(natDict.get('c' + c));
  return ee.Feature(null, {code: c, name: NAMES[i], area_km2: a, pct: a.divide(natTotal).multiply(100)});
}));
// 4. Legend
var legend = ee.FeatureCollection(CODES.map(function (c, i) {
  return ee.Feature(null, {code: c, name: NAMES[i], colour: COLS[i]});
}));

// Map
var vis = {min: 10, max: 100, palette: (function () {
  var p = [];
  for (var v = 10; v <= 100; v++) { var i = CODES.indexOf(v); p.push(i >= 0 ? COLS[i].slice(1) : '000000'); }
  return p; })()};
Map.centerObject(nga, 6);
Map.addLayer(wc.clip(nga), vis, 'WorldCover 2021 (10 m)');
Map.addLayer(ee.Image().byte().paint(states, 0, 1), {palette: ['333333']}, 'States');
Map.addLayer(ee.Image().byte().paint(ee.FeatureCollection([ee.Feature(inset)]), 0, 3), {palette: ['000000']}, 'Port Harcourt inset');

// Console
print('States in GAUL level1:', states.size());
print('Legend', legend);
print('Inset area km2:', inset.area(1).divide(1e6));
print('Port Harcourt inset class areas (km2)', groupsToDict(areaImg.reduceRegion({reducer: grouped, geometry: inset,
  scale: 10, maxPixels: 1e13}).get('groups')));

// Exports
Export.image.toDrive({image: national30, description: 'worldcover_nigeria_30m', fileNamePrefix: 'worldcover_nigeria_30m',
  folder: FOLDER, region: ngaGeom.bounds(), crs: 'EPSG:4326', scale: 30, maxPixels: 1e13, fileFormat: 'GeoTIFF'});
Export.image.toDrive({image: inset10, description: 'worldcover_portharcourt_10m', fileNamePrefix: 'worldcover_portharcourt_10m',
  folder: FOLDER, region: inset, crs: 'EPSG:32632', scale: 10, maxPixels: 1e13, fileFormat: 'GeoTIFF'});
Export.table.toDrive({collection: byState, description: 'landcover_by_state', fileNamePrefix: 'landcover_by_state',
  folder: FOLDER, fileFormat: 'CSV', selectors: ['ADM1_NAME'].concat(KEYS)});
Export.table.toDrive({collection: national, description: 'landcover_national', fileNamePrefix: 'landcover_national',
  folder: FOLDER, fileFormat: 'CSV', selectors: ['code', 'name', 'area_km2', 'pct']});
Export.table.toDrive({collection: legend, description: 'legend', fileNamePrefix: 'legend',
  folder: FOLDER, fileFormat: 'CSV', selectors: ['code', 'name', 'colour']});

// 5. Small 300 m preview for page-layout mockups (under the 10 MB download limit).
// Downsampled by Earth Engine's own pyramid at export; reduceResolution hits the 8192 px reprojection cap here.
var preview300 = wc.clip(nga).toByte().rename('landcover');
Export.image.toDrive({image: preview300, description: 'worldcover_nigeria_300m_preview', fileNamePrefix: 'worldcover_nigeria_300m_preview',
  folder: FOLDER, region: ngaGeom.bounds(), crs: 'EPSG:32632', scale: 300, maxPixels: 1e13, fileFormat: 'GeoTIFF'});
