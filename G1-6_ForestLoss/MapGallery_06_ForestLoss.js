// MapGallery_06_ForestLoss — Nigeria forest loss 2001-2024 (Hansen GFC v1.12)
var FOLDER = 'GEE_MapGallery_06_ForestLoss';
var CRS = 'EPSG:32632';
var nga = ee.FeatureCollection('FAO/GAUL/2015/level0').filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var states = ee.FeatureCollection('FAO/GAUL/2015/level1').filter(ee.Filter.eq('ADM0_NAME', 'Nigeria'));
var FOCUS = ['Cross River', 'Ondo', 'Edo'];
var focus = states.filter(ee.Filter.inList('ADM1_NAME', FOCUS));
var focusRegion = focus.geometry().bounds();

var gfc = ee.Image('UMD/hansen/global_forest_change_2024_v1_12');
var forest2000 = gfc.select('treecover2000').gte(30).rename('forest2000');
var ly = gfc.select('lossyear');
var loss = gfc.select('loss').eq(1).and(forest2000).rename('loss');

// Per-state statistics image (km2), one band per year
var area = ee.Image.pixelArea().divide(1e6);
var bands = [forest2000.multiply(area).rename('f2000_km2'), loss.multiply(area).rename('loss_km2')];
var YEAR_FIELDS = [];
for (var y = 1; y <= 24; y++) {
  var name = 'l' + (2000 + y);
  YEAR_FIELDS.push(name);
  bands.push(loss.and(ly.eq(y)).multiply(area).rename(name));
}
var statImg = ee.Image.cat(bands);

var stats = statImg.reduceRegions({
  collection: states.select(['ADM1_NAME']),
  reducer: ee.Reducer.sum(),
  scale: 30,
  tileScale: 4
}).map(function (f) {
  var f0 = ee.Number(f.get('f2000_km2'));
  var pct = ee.Algorithms.If(f0.gt(0), ee.Number(f.get('loss_km2')).divide(f0).multiply(100), 0);
  return f.set('pct_lost', pct);
});
var FIELDS = ['ADM1_NAME', 'f2000_km2', 'loss_km2', 'pct_lost'].concat(YEAR_FIELDS);

// Focus-state rasters (byte). loss_year stores lossyear 1-24 (year = value + 2000); 0 = no loss
var lossYearByte = ly.multiply(loss).toByte().clip(focus).unmask(0).rename('loss_year');
var forestByte = forest2000.toByte().clip(focus).unmask(0).rename('forest2000');

// Map
Map.centerObject(nga, 6);
Map.addLayer(forest2000.selfMask(), {palette: ['1b7837']}, 'Forest 2000 (>=30% cover)');
Map.addLayer(ly.updateMask(loss).add(2000), {min: 2001, max: 2024, palette: ['ffffb2', 'fecc5c', 'fd8d3c', 'f03b20', 'bd0026']}, 'Loss year 2001-2024');
Map.addLayer(ee.Image().byte().paint(states, 0, 1), {palette: ['444444']}, 'States');
Map.addLayer(ee.Image().byte().paint(focus, 0, 3), {palette: ['0000ff']}, 'Focus states');

// Console (lightweight only; per-state stats go to the export)
print('States in GAUL level1:', states.size());
print('Focus states found:', focus.aggregate_array('ADM1_NAME'));
print('Hansen bands:', gfc.bandNames());

// Shapefiles need one geometry type: keep only the polygon parts of each GAUL state
function polygonsOnly(f) {
  var g = f.geometry();
  var parts = ee.List(ee.Algorithms.If(ee.String(g.type()).equals('GeometryCollection'), g.geometries(), [g]));
  var coords = parts.iterate(function (p, acc) {
    p = ee.Geometry(p);
    var t = ee.String(p.type());
    return ee.Algorithms.If(t.equals('Polygon'), ee.List(acc).add(p.coordinates()),
      ee.Algorithms.If(t.equals('MultiPolygon'), ee.List(acc).cat(p.coordinates()), acc));
  }, ee.List([]));
  return f.setGeometry(ee.Geometry.MultiPolygon(coords));
}

// Exports
Export.table.toDrive({collection: stats.select(FIELDS).map(polygonsOnly), description: 'forest_loss_by_state_SHP',
  fileNamePrefix: 'forest_loss_by_state', folder: FOLDER, fileFormat: 'SHP'});
Export.table.toDrive({collection: stats, description: 'forest_loss_by_state_CSV',
  fileNamePrefix: 'forest_loss_by_state', folder: FOLDER, fileFormat: 'CSV', selectors: FIELDS});
Export.image.toDrive({image: lossYearByte, description: 'loss_year_focus_states', fileNamePrefix: 'loss_year_focus_states',
  folder: FOLDER, region: focusRegion, crs: CRS, scale: 30, maxPixels: 1e13, fileFormat: 'GeoTIFF'});
Export.image.toDrive({image: forestByte, description: 'forest2000_focus_states', fileNamePrefix: 'forest2000_focus_states',
  folder: FOLDER, region: focusRegion, crs: CRS, scale: 30, maxPixels: 1e13, fileFormat: 'GeoTIFF'});
