// =====================================================================
// MapGallery_04_FireBelt — The fire belt of Nigeria (2001-2025)
// Data: MODIS/061/MCD64A1 (BurnDate: day of year burned, 0 = not burned)
// Outputs -> Google Drive folder GEE_MapGallery_04_FireBelt
// =====================================================================

var CRS = 'EPSG:4326';
var SCALE = 500;
var FOLDER = 'GEE_MapGallery_04_FireBelt';
var Y0 = 2001, Y1 = 2025;

// ---------- Study area ----------
var nigeria = ee.FeatureCollection('FAO/GAUL/2015/level0')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var aoi = nigeria.geometry();
var states = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'))
  .select(['ADM1_NAME', 'ADM1_CODE']);

Map.centerObject(nigeria, 6);
Map.setOptions('HYBRID');

// ---------- Data ----------
var mcd = ee.ImageCollection('MODIS/061/MCD64A1')
  .select('BurnDate')
  .filterDate(Y0 + '-01-01', (Y1 + 1) + '-01-01');

print('MCD64A1 monthly images 2001-2025 (expect 300):', mcd.size());
print('Latest MCD64A1 image date:',
  ee.Date(mcd.aggregate_max('system:time_start')).format('YYYY-MM-dd'));

// ---------- 1. Annual burned masks ----------
var years = ee.List.sequence(Y0, Y1);
var annual = ee.ImageCollection.fromImages(years.map(function (y) {
  y = ee.Number(y);
  var col = mcd.filter(ee.Filter.calendarRange(y, y, 'year'));
  var burned = col.map(function (im) { return im.gt(0).unmask(0); })
    .max().unmask(0).rename('burned').toByte();
  return burned.set('year', y).set('n_months', col.size());
}));
print('Months available per year:', annual.aggregate_array('n_months'));

// ---------- 2. Burn frequency (0-25 years) ----------
var burnFreq = annual.sum().rename('burn_frequency').clip(aoi).toByte();

// ---------- 3. Peak burn month (mode of calendar month where BurnDate > 0) ----------
var monthImgs = mcd.map(function (im) {
  var m = ee.Date(im.get('system:time_start')).get('month');
  return ee.Image.constant(m).toByte().rename('month').updateMask(im.gt(0));
});
var peakMonth = monthImgs.reduce(ee.Reducer.mode())
  .rename('peak_burn_month').clip(aoi).toByte();

// ---------- Burned area stack (km2 per year as bands) ----------
var pxKm2 = ee.Image.pixelArea().divide(1e6);
var bandNames = years.map(function (y) {
  return ee.String('b').cat(ee.Number(y).format('%d'));
});
var areaStack = annual.map(function (im) { return im.multiply(pxKm2); })
  .toBands().rename(bandNames)
  .addBands(pxKm2.rename('area_km2'));

// ---------- 4. Per state ----------
var stateStats = areaStack.reduceRegions({
  collection: states,
  reducer: ee.Reducer.sum(),
  scale: SCALE,
  crs: CRS,
  tileScale: 8
});
stateStats = stateStats.map(function (f) {
  var vals = ee.List(bandNames.map(function (b) { return f.getNumber(b); }));
  var meanKm2 = ee.Number(vals.reduce(ee.Reducer.mean()));
  var stArea = f.getNumber('area_km2');
  return f.set({
    mean_km2: meanKm2,
    pct_yr: meanKm2.divide(stArea).multiply(100)
  });
});
var stateFields = ee.List(['ADM1_NAME', 'ADM1_CODE', 'area_km2', 'mean_km2', 'pct_yr'])
  .cat(bandNames);
stateStats = stateStats.select(stateFields);

print('Burned area by state (mean km2/yr, % of state burned/yr):',
  stateStats.select(['ADM1_NAME', 'mean_km2', 'pct_yr']).sort('pct_yr', false));

// ---------- 5. National burned area per year ----------
var natSums = areaStack.reduceRegion({
  reducer: ee.Reducer.sum(),
  geometry: aoi,
  scale: SCALE,
  crs: CRS,
  maxPixels: 1e13,
  tileScale: 8
});
var natArea = natSums.getNumber('area_km2');
var byYear = ee.FeatureCollection(years.map(function (y) {
  var b = ee.String('b').cat(ee.Number(y).format('%d'));
  var km2 = natSums.getNumber(b);
  return ee.Feature(null, {
    year: ee.Number(y).toInt(),
    burned_km2: km2,
    pct_nigeria: km2.divide(natArea).multiply(100)
  });
}));
print('Nigeria area (km2, pixel-summed):', natArea);
print('National burned area per year:', byYear);
print('Mean annual national burned area (km2):', byYear.aggregate_mean('burned_km2'));

print('Burned area by year (km2):', ee.Dictionary.fromLists(
  byYear.aggregate_array('year').map(function (y) { return ee.Number(y).format('%d'); }),
  byYear.aggregate_array('burned_km2').map(function (v) { return ee.Number(v).round(); })));
print('Mean annual burned km2 by state:', ee.Dictionary.fromLists(
  stateStats.aggregate_array('ADM1_NAME'),
  stateStats.aggregate_array('mean_km2').map(function (v) { return ee.Number(v).round(); })));
print('% of state burned per year (mean):', ee.Dictionary.fromLists(
  stateStats.aggregate_array('ADM1_NAME'),
  stateStats.aggregate_array('pct_yr').map(function (v) { return ee.Number(v).multiply(100).round().divide(100); })));

print(ui.Chart.feature.byFeature(byYear, 'year', 'burned_km2')
  .setChartType('ColumnChart')
  .setOptions({
    title: 'Nigeria burned area per year, 2001-2025 (MODIS MCD64A1)',
    hAxis: { title: 'Year', format: '####' },
    vAxis: { title: 'Burned area (km²)' },
    legend: { position: 'none' },
    colors: ['#d7301f']
  }));

// ---------- Map layers ----------
var freqVis = { min: 0, max: 25,
  palette: ['#ffffff', '#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026', '#67000d'] };
var monthVis = { min: 1, max: 12,
  palette: ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf',
            '#fee090', '#fdae61', '#f46d43', '#d73027', '#a50026', '#7b3294'] };
Map.addLayer(peakMonth, monthVis, 'Peak burn month (1=Jan ... 12=Dec)', false);
Map.addLayer(burnFreq.selfMask(), freqVis, 'Burn frequency 2001-2025 (years)');
Map.addLayer(ee.Image().paint(states, 0, 1), { palette: ['#222222'] }, 'States');
Map.addLayer(ee.Image().paint(nigeria, 0, 2), { palette: ['#000000'] }, 'Nigeria');

// Shapefiles allow one geometry type: keep only the polygon parts of each state
// (some GAUL level-1 geometries carry stray LineString pieces)
function polysOnly(f) {
  var parts = f.geometry().geometries();
  var coords = parts.iterate(function (g, acc) {
    g = ee.Geometry(g); acc = ee.List(acc);
    var t = ee.String(g.type());
    return ee.Algorithms.If(t.equals('Polygon'), acc.add(g.coordinates()),
      ee.Algorithms.If(t.equals('MultiPolygon'), acc.cat(g.coordinates()), acc));
  }, ee.List([]));
  return f.setGeometry(ee.Geometry.MultiPolygon(coords, null, false));
}

// ---------- Exports ----------
Export.image.toDrive({
  image: burnFreq, description: 'burn_frequency', fileNamePrefix: 'burn_frequency',
  folder: FOLDER, region: aoi, crs: CRS, scale: SCALE, maxPixels: 1e13,
  fileFormat: 'GeoTIFF'
});
Export.image.toDrive({
  image: peakMonth, description: 'peak_burn_month', fileNamePrefix: 'peak_burn_month',
  folder: FOLDER, region: aoi, crs: CRS, scale: SCALE, maxPixels: 1e13,
  fileFormat: 'GeoTIFF'
});
Export.table.toDrive({
  collection: stateStats.map(polysOnly), description: 'burned_by_state_SHP',
  fileNamePrefix: 'burned_by_state', folder: FOLDER, fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: stateStats, description: 'burned_by_state_CSV',
  fileNamePrefix: 'burned_by_state', folder: FOLDER, fileFormat: 'CSV',
  selectors: stateFields.getInfo()
});
Export.table.toDrive({
  collection: byYear, description: 'burned_by_year',
  fileNamePrefix: 'burned_by_year', folder: FOLDER, fileFormat: 'CSV',
  selectors: ['year', 'burned_km2', 'pct_nigeria']
});
