// =====================================================================
// MapGallery_01_LakeChad_LayoutInputs
// Extra layers for the published Lake Chad layouts (render_layouts.py):
//   - 30 m water masks for 1985, 2000, 2010, 2021 (JRC) and 2025 (Landsat) -> Map 3 shorelines
//   - 30 m Landsat 8/9 water frequency 2025 as 0-100 %, 255 = no clear view   -> Map 4
//   - 2025 dry-season Landsat true-colour backdrop (150 m) and country borders -> context
// Large rasters are split into 5632 px tiles so each file stays small.
// Drive folder: LakeChad01_Map_Previews (inside GEE_MapGallery_01_LakeChad)
// =====================================================================

var CRS = 'EPSG:32633';
var region = ee.Geometry.Rectangle([12.8, 12.2, 15.8, 14.6], null, false);
var big = ee.Geometry.Rectangle([12.3, 11.8, 16.3, 15.0], null, false);
var FOLDER = 'LakeChad01_Map_Previews';

// ---------- JRC yearly water (waterClass 2 = seasonal, 3 = permanent) ----------
var yh = ee.ImageCollection('JRC/GSW1_4/YearlyHistory');
function wc(y) { return ee.Image(yh.filter(ee.Filter.eq('year', y)).first()).select('waterClass'); }

// ---------- Landsat 8/9 water frequency, 2025 ----------
function landsatWater(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1).eq(0).and(qa.bitwiseAnd(1 << 1).eq(0)).and(qa.bitwiseAnd(1 << 2).eq(0))
    .and(qa.bitwiseAnd(1 << 3).eq(0)).and(qa.bitwiseAnd(1 << 4).eq(0));
  var sr = img.select('SR_B.').multiply(0.0000275).add(-0.2);
  return sr.normalizedDifference(['SR_B3', 'SR_B6']).gt(0).rename('water').updateMask(clear);
}
var ls = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2').merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'))
  .filterBounds(region);
var wcol = ls.filterDate('2025-01-01', '2026-01-01').map(landsatWater);
var freq = wcol.sum().toFloat().divide(wcol.count());
var freqByte = freq.multiply(100).round().unmask(255).clip(region).toByte();   // 0-100 %, 255 = no clear view

// ---------- Water masks per year (band order w1985, w2000, w2010, w2021, w2025) ----------
var epochs = ee.Image.cat(
  wc(1985).gte(2).unmask(0), wc(2000).gte(2).unmask(0), wc(2010).gte(2).unmask(0),
  wc(2021).gte(2).unmask(0), freq.gte(0.25).unmask(0)
).rename(['w1985', 'w2000', 'w2010', 'w2021', 'w2025']).clip(region).toByte();

// ---------- Context: 2025 dry-season true colour and country borders ----------
function scaleSR(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1 << 3).eq(0).and(qa.bitwiseAnd(1 << 4).eq(0)).and(qa.bitwiseAnd(1 << 1).eq(0));
  return img.select(['SR_B4', 'SR_B3', 'SR_B2']).multiply(0.0000275).add(-0.2).updateMask(clear);
}
var rgb = ls.filterDate('2025-01-01', '2025-05-01').map(scaleSR).median()
  .visualize({min: 0.0, max: 0.32, gamma: 1.3}).clip(region);
var borders = ee.FeatureCollection('FAO/GAUL/2015/level0').filterBounds(big)
  .map(function (f) { return f.intersection(big, 100).select(['ADM0_NAME']); });

Map.centerObject(region, 8);
Map.addLayer(rgb, {}, 'Backdrop 2025');
Map.addLayer(freqByte.updateMask(freqByte.lt(255)), {min: 0, max: 100, palette: ['fff7bc', '41b6c4', '081d58']}, 'Water frequency 2025');

// ---------- Exports ----------
Export.image.toDrive({image: freqByte, description: 'LakeChad_final_freq2025_30m', folder: FOLDER,
  fileNamePrefix: 'LakeChad_final_freq2025_30m', region: region, crs: CRS, scale: 30, maxPixels: 1e13, fileDimensions: 5632});
Export.image.toDrive({image: epochs, description: 'LakeChad_final_epochs_30m', folder: FOLDER,
  fileNamePrefix: 'LakeChad_final_epochs_30m', region: region, crs: CRS, scale: 30, maxPixels: 1e13, fileDimensions: 5632});
Export.image.toDrive({image: rgb, description: 'LakeChad_preview_rgb2025_150m', folder: FOLDER,
  fileNamePrefix: 'LakeChad_preview_rgb2025_150m', region: region, crs: CRS, scale: 150, maxPixels: 1e13});
Export.table.toDrive({collection: borders, description: 'LakeChad_preview_borders', folder: FOLDER,
  fileNamePrefix: 'LakeChad_preview_borders', fileFormat: 'GeoJSON'});
