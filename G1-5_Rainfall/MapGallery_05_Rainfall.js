// MapGallery_05_Rainfall — Nigeria rainfall gradient (1991-2020 climatology) and latest-year anomaly
// Data: UCSB-CHG/CHIRPS/DAILY | Boundaries: FAO/GAUL/2015 | EPSG:4326, 5566 m

var FOLDER = 'GEE_MapGallery_05_Rainfall';
var CRS = 'EPSG:4326';
var SCALE = 5566;

// ---- Study area ----
var nigeria = ee.FeatureCollection('FAO/GAUL/2015/level0')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var region = nigeria.geometry();
var states = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));

// ---- Data ----
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').select('precipitation');

// Annual total for a given year
var annualTotal = function(y) {
  y = ee.Number(y);
  var start = ee.Date.fromYMD(y, 1, 1);
  return chirps.filterDate(start, start.advance(1, 'year'))
    .sum().rename('rain_mm').set('year', y);
};

// ---- 1. Climatology 1991-2020 (mean of 30 annual totals) ----
var annuals = ee.ImageCollection(ee.List.sequence(1991, 2020).map(annualTotal));
print('Annual totals used for climatology (should be 30):', annuals.size());
var climatology = annuals.mean().rename('clim_mm').clip(region).toFloat();

// ---- 2. Target year: 2025 if complete, else 2024 ----
var n2025 = chirps.filterDate('2025-01-01', '2026-01-01').size();
var n2024 = chirps.filterDate('2024-01-01', '2025-01-01').size();
print('Daily CHIRPS images in 2025 (full year = 365):', n2025);
print('Daily CHIRPS images in 2024 (full year = 366):', n2024);
var targetYear = ee.Number(ee.Algorithms.If(n2025.gte(365), 2025, 2024));
print('TARGET YEAR USED:', targetYear);
print(ee.String(ee.Algorithms.If(n2025.gte(365),
  '2025 has a full year of daily images, using 2025.',
  '2025 is NOT complete in CHIRPS daily; falling back to 2024.')));

var target = annualTotal(targetYear).rename('target_mm').clip(region).toFloat();

// ---- 3. Anomaly % (per pixel) ----
var anomaly = target.subtract(climatology).divide(climatology).multiply(100)
  .rename('anom_pct').toFloat();

// ---- National summary ----
var stack = climatology.addBands(target).addBands(anomaly);
var natStats = stack.reduceRegion({
  reducer: ee.Reducer.mean().combine(ee.Reducer.minMax(), '', true),
  geometry: region, crs: CRS, scale: SCALE, maxPixels: 1e13
});
print('Nigeria-wide stats (mean / min / max):', natStats);

// ---- 4. Per-state stats ----
// State anomaly = (state mean 2025 total - state mean climatology) / state mean climatology x 100,
// so each state's % can be checked against its two rainfall columns.
var stateRaw = climatology.addBands(target).reduceRegions({
  collection: states.select(['ADM1_NAME']),
  reducer: ee.Reducer.mean(),
  crs: CRS, scale: SCALE, tileScale: 4
});
print('States with no CHIRPS value (should be empty):',
  stateRaw.filter(ee.Filter.notNull(['clim_mm']).not()).aggregate_array('ADM1_NAME'));
var stateStats = stateRaw.filter(ee.Filter.notNull(['clim_mm', 'target_mm'])).map(function(f) {
  var c = ee.Number(f.get('clim_mm'));
  var t = ee.Number(f.get('target_mm'));
  return ee.Feature(f.geometry(), {
    ADM1_NAME: f.get('ADM1_NAME'),
    clim_mm: c,
    tgt_mm: t,
    anom_pct: t.subtract(c).divide(c).multiply(100),
    tgt_year: targetYear
  });
}).sort('anom_pct');
print('Per-state rainfall (sorted by anomaly %):', stateStats);
print('Number of states:', stateStats.size());

// ---- Plain-text summaries for the Console ----
var nat = ee.Dictionary(natStats);
print('NATIONAL SUMMARY:', ee.List(nat.keys()).map(function(k) {
  return ee.String(k).cat('=').cat(ee.Number(nat.get(k)).format('%.1f'));
}).join(' | '));
print('STATE TABLE (state | clim_mm | tgt_mm | anom_pct):', stateStats.toList(50).map(function(f) {
  f = ee.Feature(f);
  return ee.String(f.get('ADM1_NAME'))
    .cat(' | ').cat(ee.Number(f.get('clim_mm')).format('%.0f'))
    .cat(' | ').cat(ee.Number(f.get('tgt_mm')).format('%.0f'))
    .cat(' | ').cat(ee.Number(f.get('anom_pct')).format('%.1f'));
}).join(' ;; '));

// ---- Map ----
Map.centerObject(nigeria, 6);
var rainPal = ['#f7fbff', '#c6dbef', '#6baed6', '#2171b5', '#08306b'];
var anomPal = ['#8c510a', '#d8b365', '#f6e8c3', '#f5f5f5', '#c7eae5', '#5ab4ac', '#01665e'];
Map.addLayer(climatology, {min: 300, max: 3000, palette: rainPal}, 'Climatology 1991-2020 (mm/yr)');
Map.addLayer(target, {min: 300, max: 3000, palette: rainPal}, 'Target-year total (mm)', false);
Map.addLayer(anomaly, {min: -40, max: 40, palette: anomPal}, 'Anomaly (%)');
Map.addLayer(ee.Image().byte().paint(states, 1, 1), {palette: ['333333']}, 'States');
Map.addLayer(ee.Image().byte().paint(nigeria, 1, 2), {palette: ['000000']}, 'Nigeria');

// ---- Exports ----
var exportImg = function(img, name) {
  Export.image.toDrive({
    image: img, description: name, fileNamePrefix: name, folder: FOLDER,
    region: region, crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF'
  });
};
exportImg(climatology, 'rain_climatology_1991_2020');
exportImg(target, 'rain_target_year');
exportImg(anomaly, 'rain_anomaly_pct');

// Shapefiles need a single geometry type: keep only polygon parts of each state
var polygonsOnly = function(f) {
  var parts = f.geometry().geometries().map(function(g) {
    g = ee.Geometry(g);
    return ee.Algorithms.If(ee.String(g.type()).equals('Polygon'), g.coordinates(), null);
  }, true);
  return f.setGeometry(ee.Geometry.MultiPolygon(parts, null, false));
};
var stateStatsShp = stateStats.map(polygonsOnly);
print('SHP geometry types (should be MultiPolygon only):',
  stateStatsShp.map(function(f) { return f.set('gtype', f.geometry().type()); })
    .aggregate_array('gtype').distinct());

Export.table.toDrive({
  collection: stateStatsShp, description: 'rain_by_state_SHP',
  fileNamePrefix: 'rain_by_state', folder: FOLDER, fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: stateStats, description: 'rain_by_state_CSV',
  fileNamePrefix: 'rain_by_state', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['ADM1_NAME', 'clim_mm', 'tgt_mm', 'anom_pct', 'tgt_year']
});
