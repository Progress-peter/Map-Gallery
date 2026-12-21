// MapGallery_07_CityGrowth — built-up growth of four Nigerian cities, GHSL 1975-2030
var FOLDER = 'GEE_MapGallery_07_CityGrowth';
var CRS = 'EPSG:32632';
var SCALE = 100;
var EPOCHS = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030];
var CITIES = [
  {name: 'Abuja', lon: 7.4951, lat: 9.0579},
  {name: 'Kano', lon: 8.5920, lat: 12.0022},
  {name: 'PortHarcourt', lon: 7.0498, lat: 4.8156},
  {name: 'Onitsha', lon: 6.7850, lat: 6.1413}
];
var buffers = ee.FeatureCollection(CITIES.map(function (c) {
  return ee.Feature(ee.Geometry.Point([c.lon, c.lat]).buffer(30000), {city: c.name, lon: c.lon, lat: c.lat});
}));

function builtImg(yr) {
  return ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/' + yr).select('built_surface').gte(1000);
}
// First-built epoch: earliest epoch year with built_surface >= 1000 m2; masked if never built
var firstBuilt = ee.ImageCollection(EPOCHS.map(function (yr) {
  return builtImg(yr).selfMask().multiply(yr).toUint16().rename('first_built');
})).min().toUint16();

// Built-up km2 per city per epoch
var area = ee.Image.pixelArea().divide(1e6);
var rows = [];
CITIES.forEach(function (c) {
  var geom = buffers.filter(ee.Filter.eq('city', c.name)).geometry();
  EPOCHS.forEach(function (yr) {
    var km2 = builtImg(yr).multiply(area).reduceRegion({reducer: ee.Reducer.sum(), geometry: geom,
      crs: CRS, scale: SCALE, maxPixels: 1e13}).get('built_surface');
    rows.push(ee.Feature(null, {city: c.name, year: yr, built_km2: km2, modelled: (yr >= 2025) ? 'true' : 'false'}));
  });
});
var table = ee.FeatureCollection(rows);

// Map
Map.centerObject(buffers, 7);
var pal = ['67001f', 'b2182b', 'd6604d', 'f4a582', 'fddbc7', 'f7f7f7', 'd1e5f0', '92c5de', '4393c3', '2166ac', '053061', '000000'];
Map.addLayer(firstBuilt, {min: 1975, max: 2030, palette: pal}, 'First-built epoch');
Map.addLayer(ee.Image().byte().paint(buffers, 0, 2), {palette: ['000000']}, '30 km buffers');

// Console
print('Built-up km2 by city and epoch', table);
print(ui.Chart.feature.groups(table, 'year', 'built_km2', 'city')
  .setChartType('LineChart')
  .setOptions({title: 'Built-up area within 30 km (km2); 2025-2030 modelled', hAxis: {title: 'Epoch'}, vAxis: {title: 'km2'}}));

// Exports
CITIES.forEach(function (c) {
  var geom = buffers.filter(ee.Filter.eq('city', c.name)).geometry();
  Export.image.toDrive({image: firstBuilt.clip(geom), description: 'first_built_epoch_' + c.name,
    fileNamePrefix: 'first_built_epoch_' + c.name, folder: FOLDER, region: geom, crs: CRS, scale: SCALE,
    maxPixels: 1e13, fileFormat: 'GeoTIFF'});
});
Export.table.toDrive({collection: table, description: 'built_area_by_epoch', fileNamePrefix: 'built_area_by_epoch',
  folder: FOLDER, fileFormat: 'CSV', selectors: ['city', 'year', 'built_km2', 'modelled']});
Export.table.toDrive({collection: buffers, description: 'city_buffers', fileNamePrefix: 'city_buffers',
  folder: FOLDER, fileFormat: 'SHP'});
