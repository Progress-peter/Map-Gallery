// =====================================================================
// MapGallery_03_SahelTrend
// G1-3  Sahel greening or browning, 2001-2025 (northern Nigeria)
// MODIS MOD13Q1 v061 growing-season (Jul-Oct) NDVI trend:
// Sen's slope + Mann-Kendall (Kendall's tau) significance
// Output folder: GEE_MapGallery_03_SahelTrend
// Author: Progress Peter Akpan
// =====================================================================

// ---------------- Settings ----------------
var STATES = ['Sokoto', 'Kebbi', 'Zamfara', 'Katsina', 'Kano',
              'Jigawa', 'Yobe', 'Borno', 'Bauchi', 'Gombe'];
var FOLDER = 'GEE_MapGallery_03_SahelTrend';
var CRS = 'EPSG:4326';
var SCALE = 250;
var START_YEAR = 2001;
var END_YEAR = 2025;
var MIN_VALID_YEARS = 20;   // pixel needs >= 20 of 25 valid growing-season means

// ---------------- Boundaries ----------------
var gaul1 = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var gaul2 = ee.FeatureCollection('FAO/GAUL/2015/level2')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));

var states = gaul1.filter(ee.Filter.inList('ADM1_NAME', STATES))
  .select(['ADM1_NAME']);
var matched = states.aggregate_array('ADM1_NAME').sort();
print('1. Requested states:', STATES);
print('1. Matched GAUL ADM1_NAME values:', matched);
print('1. Matched count (expect 10):', states.size());
print('1. Unmatched names (should be empty):', ee.List(STATES).removeAll(matched));

var lgas = gaul2.filter(ee.Filter.inList('ADM1_NAME', STATES))
  .select(['ADM1_NAME', 'ADM2_NAME']);
print('1. LGAs in study area:', lgas.size());

var aoi = states.geometry();
var exportRegion = aoi.bounds();

// ---------------- MODIS NDVI ----------------
var modis = ee.ImageCollection('MODIS/061/MOD13Q1');

function prepNdvi(img) {
  var good = img.select('SummaryQA').lte(1);          // 0 = good, 1 = marginal
  return img.select('NDVI').multiply(0.0001)
    .updateMask(good)
    .rename('ndvi')
    .copyProperties(img, ['system:time_start']);
}

// 1. Yearly growing-season (Jul-Oct) mean NDVI with 'year' and 'ndvi' float bands
var years = ee.List.sequence(START_YEAR, END_YEAR);
var yearly = ee.ImageCollection.fromImages(years.map(function (y) {
  y = ee.Number(y);
  var season = modis
    .filter(ee.Filter.calendarRange(y, y, 'year'))
    .filter(ee.Filter.calendarRange(7, 10, 'month'))
    .map(prepNdvi);
  var ndvi = season.mean().rename('ndvi').toFloat();
  var yearBand = ee.Image.constant(y).toFloat().rename('year')
    .updateMask(ndvi.mask());
  return yearBand.addBands(ndvi)
    .set('year', y)
    .set('n_composites', season.size())
    .set('system:time_start', ee.Date.fromYMD(y, 8, 15).millis());
}));
print('2. Yearly images:', yearly.size());
print('2. Band names of a yearly image:', yearly.first().bandNames());
print('2. MOD13Q1 16-day composites per Jul-Oct season:', yearly.aggregate_array('n_composites'));

var validYears = yearly.select('ndvi').count().rename('valid_years');
var validMask = validYears.gte(MIN_VALID_YEARS);

// 2. Sen's slope (x = year, y = ndvi)
var sens = yearly.select(['year', 'ndvi']).reduce(ee.Reducer.sensSlope());
print('3. sensSlope output bands:', sens.bandNames());
var slopeDec = sens.select('slope').multiply(10)
  .updateMask(validMask)
  .rename('slope_dec').toFloat();

// 3. Mann-Kendall significance via Kendall's tau
var kendall = yearly.select(['year', 'ndvi']).reduce(ee.Reducer.kendallsCorrelation(2));
print('3. kendallsCorrelation output bands:', kendall.bandNames());
// The kendallsCorrelation 'p-value' band is fully masked in image mode (checked
// below), so the two-sided Mann-Kendall p-value is derived from tau:
//   S = tau * n(n-1)/2,  Var(S) = n(n-1)(2n+5)/18,
//   Z = (|S| - 1) / sqrt(Var(S)),  p = erfc(Z / sqrt(2))
var tau = kendall.select('tau');
print('3. Built-in p-value band (valid pixels at 5 km; null = masked):',
  kendall.select('p.*').reduceRegion({reducer: ee.Reducer.count(), geometry: aoi,
    crs: CRS, scale: 5000, maxPixels: 1e13}));
var n = validYears.toFloat();
var S = tau.multiply(n).multiply(n.subtract(1)).divide(2);
var varS = n.multiply(n.subtract(1)).multiply(n.multiply(2).add(5)).divide(18);
var Z = S.abs().subtract(1).max(0).divide(varS.sqrt());
var pval = Z.divide(Math.sqrt(2)).erfc().rename('p_value');
print('3. Tau and derived p-value range (5 km check):',
  tau.addBands(pval).updateMask(validMask).reduceRegion({
    reducer: ee.Reducer.minMax(), geometry: aoi, crs: CRS, scale: 5000, maxPixels: 1e13}));
var significant = pval.lt(0.05);

var trendClass = ee.Image(0)
  .where(significant.and(slopeDec.gt(0)), 1)
  .where(significant.and(slopeDec.lt(0)), -1)
  .updateMask(validMask)
  .rename('trend_class').toInt8();

// 4. Long-term mean growing-season NDVI 2001-2025
var ndviMean = yearly.select('ndvi').mean()
  .updateMask(validMask)
  .rename('ndvi_mean').toFloat();

// ---------------- Clip for display / export ----------------
var slopeOut = slopeDec.clipToCollection(states);
var classOut = trendClass.clipToCollection(states);
var meanOut = ndviMean.clipToCollection(states);

// ---------------- Zonal statistics ----------------
var statImg = slopeDec
  .addBands(trendClass.eq(1).multiply(100).rename('pct_green'))
  .addBands(trendClass.eq(-1).multiply(100).rename('pct_brown'))
  .updateMask(validMask);

var aoiStats = statImg.addBands(ndviMean).reduceRegion({
  reducer: ee.Reducer.mean(), geometry: aoi, crs: CRS, scale: SCALE,
  maxPixels: 1e13, tileScale: 4
});
print('4. Study area: mean slope per decade, % sig. greening, % sig. browning, mean NDVI:', aoiStats);

// 5a. Per state
var byState = statImg.reduceRegions({
  collection: states, reducer: ee.Reducer.mean(), crs: CRS, scale: SCALE, tileScale: 4
});
print('5. Trend by state (NDVI change/decade | % sig. greening | % sig. browning):',
  byState.sort('slope_dec', false).map(function (f) {
    return f.set('row', ee.String(f.get('ADM1_NAME')).cat(': ')
      .cat(ee.Number(f.get('slope_dec')).format('%.4f')).cat(' | ')
      .cat(ee.Number(f.get('pct_green')).format('%.1f')).cat('% | ')
      .cat(ee.Number(f.get('pct_brown')).format('%.1f')).cat('%'));
  }).aggregate_array('row'));

// 5b. Per LGA
var byLga = statImg.reduceRegions({
  collection: lgas, reducer: ee.Reducer.mean(), crs: CRS, scale: SCALE, tileScale: 4
});

// Some GAUL level2 geometries are GeometryCollections with stray LineStrings,
// which shapefiles reject. Keep only the polygon parts for the SHP export.
function polygonsOnly(f) {
  var parts = f.geometry().geometries().map(function (g) {
    g = ee.Geometry(g);
    return ee.Algorithms.If(ee.String(g.type()).equals('Polygon'), g.coordinates(), null);
  }, true);
  return f.setGeometry(ee.Geometry.MultiPolygon(parts));
}
var byLgaShp = byLga.map(polygonsOnly);

// ---------------- Map ----------------
Map.centerObject(states, 6);
Map.setOptions('HYBRID');
Map.addLayer(meanOut, {min: 0.1, max: 0.7,
  palette: ['8c510a', 'd8b365', 'f6e8c3', 'c7e9c0', '74c476', '238b45', '00441b']},
  'Mean Jul-Oct NDVI 2001-2025');
Map.addLayer(slopeOut, {min: -0.1, max: 0.1,
  palette: ['8c510a', 'd8b365', 'f6e8c3', 'f5f5f5', 'c7eae5', '5ab4ac', '01665e']},
  'NDVI change per decade (Sen)');
Map.addLayer(classOut, {min: -1, max: 1, palette: ['b2182b', 'eeeeee', '1a9850']},
  'Trend class (1 greening, -1 browning)');
Map.addLayer(lgas.style({color: '555555', fillColor: '00000000', width: 0.5}), {}, 'LGAs', false);
Map.addLayer(states.style({color: '000000', fillColor: '00000000', width: 1.5}), {}, 'States');

// ---------------- Exports ----------------
// Note: trend_class.tif is written with masked pixels as 0; clip it to the
// state boundaries before mapping (the ArcPy builder does this).
Export.image.toDrive({image: slopeOut, description: 'ndvi_slope_per_decade',
  fileNamePrefix: 'ndvi_slope_per_decade', folder: FOLDER, region: exportRegion,
  crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF', formatOptions: {noData: -9999}});
Export.image.toDrive({image: classOut, description: 'trend_class',
  fileNamePrefix: 'trend_class', folder: FOLDER, region: exportRegion,
  crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF', formatOptions: {noData: -128}});
Export.image.toDrive({image: meanOut, description: 'ndvi_mean_2001_2025',
  fileNamePrefix: 'ndvi_mean_2001_2025', folder: FOLDER, region: exportRegion,
  crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF', formatOptions: {noData: -9999}});

Export.table.toDrive({collection: byState, description: 'trend_by_state_shp',
  fileNamePrefix: 'trend_by_state', folder: FOLDER, fileFormat: 'SHP',
  selectors: ['ADM1_NAME', 'slope_dec', 'pct_green', 'pct_brown']});
Export.table.toDrive({collection: byState, description: 'trend_by_state_csv',
  fileNamePrefix: 'trend_by_state', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['ADM1_NAME', 'slope_dec', 'pct_green', 'pct_brown']});
Export.table.toDrive({collection: byLgaShp, description: 'trend_by_lga',
  fileNamePrefix: 'trend_by_lga', folder: FOLDER, fileFormat: 'SHP',
  selectors: ['ADM1_NAME', 'ADM2_NAME', 'slope_dec', 'pct_green', 'pct_brown']});
