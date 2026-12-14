// =====================================================================
// MapGallery_01_LakeChad
// Lake Chad's shrinking surface water: JRC GSW 1.4 (1984-2021) + Landsat 8/9 (2025)
// Study area: lon 12.8-15.8, lat 12.2-14.6 | EPSG:32633 | 30 m
// Drive: GEE_MapGallery_01_LakeChad / LakeChad01_Rasters, LakeChad01_Vectors, LakeChad01_Tables
// =====================================================================

var CRS = 'EPSG:32633';
var SCALE = 30;
var region = ee.Geometry.Rectangle([12.8, 12.2, 15.8, 14.6], null, false);

// Drive subfolders (inside GEE_MapGallery_01_LakeChad)
var F_RAS = 'LakeChad01_Rasters';
var F_VEC = 'LakeChad01_Vectors';
var F_TAB = 'LakeChad01_Tables';

Map.centerObject(region, 8);
Map.setOptions('HYBRID');

// ---------- Context: country boundaries (FAO GAUL 2015 level 0) ----------
var gaul0 = ee.FeatureCollection('FAO/GAUL/2015/level0').filterBounds(region);
print('Countries in study area', gaul0.aggregate_array('ADM0_NAME'));

// ---------- 1. Occurrence and transition ----------
var gsw = ee.Image('JRC/GSW1_4/GlobalSurfaceWater');
var occurrence = gsw.select('occurrence').clip(region);
var transition = gsw.select('transition').clip(region);

Map.addLayer(occurrence,
  {min: 0, max: 100, palette: ['ffffcc', 'a1dab4', '41b6c4', '2c7fb8', '253494']},
  'Water occurrence 1984-2021 (%)');
Map.addLayer(transition,
  {min: 0, max: 10, palette: ['ffffff', '0000ff', '22b14c', 'd1102d', '99d9ea', 'b5e61d',
                              'e6a1aa', 'ff7f27', 'ffc90e', '7f7f7f', 'c3c3c3']},
  'Water transition class', false);

// ---------- 2. Annual water area 1985-2021 ----------
var yh = ee.ImageCollection('JRC/GSW1_4/YearlyHistory');
var pixKm2 = ee.Image.pixelArea().divide(1e6);

function waterClass(y) {
  return ee.Image(yh.filter(ee.Filter.eq('year', y)).first()).select('waterClass').clip(region);
}

var years = ee.List.sequence(1985, 2021);
// waterClass: 0 = no data, 1 = not water, 2 = seasonal, 3 = permanent
function annualAreas(scale) {
  return ee.FeatureCollection(years.map(function (y) {
    y = ee.Number(y).toInt();
    var wc = waterClass(y);
    var areaImg = ee.Image.cat(
      wc.eq(2).rename('seasonal'),
      wc.eq(3).rename('permanent'),
      wc.eq(0).rename('nodata')
    ).multiply(pixKm2);
    var a = areaImg.reduceRegion({
      reducer: ee.Reducer.sum(), geometry: region, crs: CRS, scale: scale,
      maxPixels: 1e13, tileScale: 4
    });
    var s = ee.Number(a.get('seasonal'));
    var p = ee.Number(a.get('permanent'));
    return ee.Feature(null, {
      year: y,
      seasonal_km2: s,
      permanent_km2: p,
      total_km2: s.add(p),
      nodata_km2: ee.Number(a.get('nodata'))
    });
  }));
}

// Full-resolution (30 m) table for the CSV export (computed in batch)
var annual = annualAreas(SCALE);
// 300 m preview for the Console chart/table: one multi-band reduction
// (the 30 m per-year version times out interactively; the CSV export stays at 30 m)
var stack = ee.ImageCollection(years.map(function (y) {
  var wc = waterClass(ee.Number(y).toInt());
  return ee.Image.cat(wc.eq(2), wc.eq(3), wc.eq(0)).multiply(pixKm2).rename(['s', 'p', 'n']);
})).toBands();
var sums = stack.reduceRegion({reducer: ee.Reducer.sum(), geometry: region, crs: CRS, scale: 300,
                               maxPixels: 1e13, tileScale: 4});
var annualPreview = ee.FeatureCollection(ee.List.sequence(0, 36).map(function (i) {
  i = ee.Number(i).toInt();
  var pre = i.format('%d').cat('_');
  var sv = ee.Number(sums.get(pre.cat('s')));
  var pv = ee.Number(sums.get(pre.cat('p')));
  return ee.Feature(null, {year: i.add(1985), seasonal_km2: sv, permanent_km2: pv,
                           total_km2: sv.add(pv), nodata_km2: ee.Number(sums.get(pre.cat('n')))});
}));

var chart = ui.Chart.feature.byFeature(annualPreview, 'year', ['seasonal_km2', 'permanent_km2', 'total_km2'])
  .setChartType('LineChart')
  .setOptions({
    title: 'Lake Chad surface water area, 1985-2021 (JRC GSW YearlyHistory, 300 m preview)',
    hAxis: {title: 'Year', format: '####'},
    vAxis: {title: 'Area (km2)'},
    lineWidth: 2, pointSize: 3,
    series: {0: {color: '41b6c4'}, 1: {color: '08306b'}, 2: {color: 'e6550d'}}
  });
print(chart);
print('Annual water area, 300 m preview [year, seasonal, permanent, total, nodata] km2',
  annualPreview.reduceColumns(ee.Reducer.toList(5),
    ['year', 'seasonal_km2', 'permanent_km2', 'total_km2', 'nodata_km2']).get('list'));

// ---------- 3. Water-extent polygons for 1985, 2000, 2010, 2021 ----------
function toPolygons(waterMask, yr, src) {
  return waterMask.selfMask().rename('water').reduceToVectors({
    geometry: region, crs: CRS, scale: 60, geometryType: 'polygon',
    eightConnected: true, labelProperty: 'water', maxPixels: 1e13, tileScale: 4
  }).map(function (f) { return f.set({year: yr, source: src}); });
}

var epochYears = [1985, 2000, 2010, 2021];
var epochColors = {1985: '08306b', 2000: '2171b5', 2010: '6baed6', 2021: 'c6dbef'};
var epochs = ee.FeatureCollection([]);
epochYears.forEach(function (y) {
  var w = waterClass(y).gte(2);
  epochs = epochs.merge(toPolygons(w, y, 'JRC_GSW14'));
  Map.addLayer(w.selfMask(), {palette: [epochColors[y]]}, 'Water extent ' + y + ' (JRC)', false);
});

// ---------- 4. Landsat 8/9 water frequency for 2025 ----------
function landsatWater(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1).eq(0)              // fill
    .and(qa.bitwiseAnd(1 << 1).eq(0))             // dilated cloud
    .and(qa.bitwiseAnd(1 << 2).eq(0))             // cirrus
    .and(qa.bitwiseAnd(1 << 3).eq(0))             // cloud
    .and(qa.bitwiseAnd(1 << 4).eq(0));            // cloud shadow
  var sr = img.select('SR_B.').multiply(0.0000275).add(-0.2);
  var mndwi = sr.normalizedDifference(['SR_B3', 'SR_B6']);
  return mndwi.gt(0).rename('water').updateMask(clear)
    .copyProperties(img, ['system:time_start']);
}

var ls2025 = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'))
  .filterBounds(region)
  .filterDate('2025-01-01', '2026-01-01');
print('Landsat 8/9 scenes in 2025', ls2025.size());

var wcol = ls2025.map(landsatWater);
var clearObs = wcol.count().rename('clear_obs').clip(region);
var freq2025 = wcol.sum().toFloat().divide(wcol.count()).rename('water_frequency').clip(region);

var seasonal2025 = freq2025.gte(0.25).and(freq2025.lt(0.75));
var permanent2025 = freq2025.gte(0.75);

Map.addLayer(clearObs, {min: 0, max: 40, palette: ['ffffff', '636363']}, 'Clear Landsat obs 2025', false);
Map.addLayer(freq2025.updateMask(freq2025.gt(0)),
  {min: 0, max: 1, palette: ['fff7bc', 'fec44f', '41b6c4', '225ea8', '081d58']},
  'Water frequency 2025 (Landsat MNDWI)');
Map.addLayer(seasonal2025.selfMask(), {palette: ['7fcdbb']}, 'Seasonal water 2025', false);
Map.addLayer(permanent2025.selfMask(), {palette: ['0c2c84']}, 'Permanent water 2025', false);

function area2025(scale) {
  var a = ee.Image.cat(seasonal2025.rename('seasonal'), permanent2025.rename('permanent'))
    .multiply(pixKm2)
    .reduceRegion({reducer: ee.Reducer.sum(), geometry: region, crs: CRS, scale: scale,
                   maxPixels: 1e13, tileScale: 4});
  var s = ee.Number(a.get('seasonal'));
  var p = ee.Number(a.get('permanent'));
  return ee.Feature(null, {year: 2025, seasonal_km2: s, permanent_km2: p, total_km2: s.add(p),
                           method: 'Landsat89_MNDWI_frequency'});
}
var area2025_30m = ee.FeatureCollection([area2025(SCALE)]);
print('2025 Landsat water area, 300 m preview (km2)', area2025(300).toDictionary());

epochs = epochs.merge(toPolygons(freq2025.gte(0.25), 2025, 'LS89_MNDWI'));
print('Polygons per year in water_extent_epochs', epochs.aggregate_histogram('year'));

// Boundaries on top
Map.addLayer(ee.Image().byte().paint({featureCollection: gaul0, color: 1, width: 2}),
  {palette: ['ff0000']}, 'Country boundaries (GAUL)');
Map.addLayer(ee.Image().byte().paint({featureCollection: ee.FeatureCollection([ee.Feature(region)]), color: 1, width: 2}),
  {palette: ['ffff00']}, 'Study area');

// ---------- Exports ----------
Export.image.toDrive({
  image: occurrence.unmask(0).clip(region).toByte(),
  description: 'LakeChad_occurrence', folder: F_RAS, fileNamePrefix: 'LakeChad_occurrence',
  region: region, crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF'
});
Export.image.toDrive({
  image: transition.unmask(0).clip(region).toByte(),
  description: 'LakeChad_transition', folder: F_RAS, fileNamePrefix: 'LakeChad_transition',
  region: region, crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF'
});
Export.image.toDrive({
  image: freq2025.unmask(-1).clip(region).toFloat(),
  description: 'LakeChad_water_frequency_2025', folder: F_RAS, fileNamePrefix: 'LakeChad_water_frequency_2025',
  region: region, crs: CRS, scale: SCALE, maxPixels: 1e13, fileFormat: 'GeoTIFF'
});
Export.table.toDrive({
  collection: epochs,
  description: 'LakeChad_water_extent_epochs', folder: F_VEC, fileNamePrefix: 'LakeChad_water_extent_epochs',
  fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: annual,
  description: 'LakeChad_annual_water_area', folder: F_TAB, fileNamePrefix: 'LakeChad_annual_water_area',
  fileFormat: 'CSV', selectors: ['year', 'seasonal_km2', 'permanent_km2', 'total_km2', 'nodata_km2']
});
Export.table.toDrive({
  collection: area2025_30m,
  description: 'LakeChad_water_area_2025_landsat', folder: F_TAB, fileNamePrefix: 'LakeChad_water_area_2025_landsat',
  fileFormat: 'CSV', selectors: ['year', 'seasonal_km2', 'permanent_km2', 'total_km2', 'method']
});
