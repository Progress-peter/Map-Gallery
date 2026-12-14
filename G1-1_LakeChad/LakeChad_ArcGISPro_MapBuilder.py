# -*- coding: utf-8 -*-
"""
LakeChad_ArcGISPro_MapBuilder.py
MapGallery_01_LakeChad: turns the Earth Engine exports into finished ArcGIS Pro maps.

What it does
  1. Finds the GEE exports in your downloaded folder (handles rasters that GEE split into tiles).
  2. Mosaics/copies the rasters into a file geodatabase, sets NoData, builds statistics.
  3. Dissolves the water-extent polygons by year, projects them to EPSG:32633 and adds area_km2.
  4. Imports the annual-area CSV tables into the geodatabase.
  5. Builds 4 styled maps + 4 A4-landscape layouts (title, legend, north arrow, scale bar, credits).
  6. Exports every layout to PDF (300 dpi) and PNG (200 dpi) in a "Map_Exports" folder.

Run it INSIDE ArcGIS Pro 3.x (Python window or a Notebook) with a project open.
Only edit the DATA_DIR line below.
"""

import os
import arcpy

# ============================ EDIT THIS ONE LINE ============================
DATA_DIR = r"C:\GIS\GEE_MapGallery_01_LakeChad"   # folder you unzipped from Google Drive
# ============================================================================

AUTHOR = "Progress Peter Akpan"
MAP_DATE = "December 2026"
BASEMAP = "Imagery"                 # or "Light Gray Canvas" / "Dark Gray Canvas"
STUDY_LL = (12.8, 12.2, 15.8, 14.6)  # lon_min, lat_min, lon_max, lat_max

GDB_NAME = "LakeChad_MapGallery.gdb"
EXPORT_DIR = os.path.join(DATA_DIR, "Map_Exports")
SR_UTM = arcpy.SpatialReference(32633)
SR_WGS = arcpy.SpatialReference(4326)

arcpy.env.overwriteOutput = True


def log(msg):
    print(msg)
    try:
        arcpy.AddMessage(msg)
    except Exception:
        pass


def find_files(prefix, ext):
    """Return all files under DATA_DIR whose name starts with prefix and ends with ext."""
    hits = []
    for root, _dirs, files in os.walk(DATA_DIR):
        if GDB_NAME in root or "Map_Exports" in root:
            continue
        for f in files:
            if f.lower().startswith(prefix.lower()) and f.lower().endswith(ext.lower()):
                hits.append(os.path.join(root, f))
    return sorted(hits)


def hex_rgb(h, alpha=100):
    h = h.lstrip("#")
    return {"RGB": [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha]}


# ----------------------------------------------------------------------------
# 1. Check inputs and create the geodatabase
# ----------------------------------------------------------------------------
if not os.path.isdir(DATA_DIR):
    raise SystemExit("DATA_DIR not found: {}  -> edit the DATA_DIR line at the top.".format(DATA_DIR))

gdb = os.path.join(DATA_DIR, GDB_NAME)
if not arcpy.Exists(gdb):
    arcpy.management.CreateFileGDB(DATA_DIR, GDB_NAME)
os.makedirs(EXPORT_DIR, exist_ok=True)
log("Geodatabase: " + gdb)

RASTERS = {
    # key: (file prefix, gdb name, pixel type, nodata value)
    "occurrence": ("LakeChad_occurrence", "occurrence_1984_2021", "8_BIT_UNSIGNED", 0),
    "transition": ("LakeChad_transition", "transition_1984_2021", "8_BIT_UNSIGNED", 0),
    "frequency": ("LakeChad_water_frequency_2025", "water_frequency_2025", "32_BIT_FLOAT", -1),
}

ras_paths = {}
for key, (prefix, name, ptype, nodata) in RASTERS.items():
    tiles = find_files(prefix, ".tif")
    if not tiles:
        log("WARNING: no .tif found for {} - skipping that map.".format(prefix))
        continue
    out = os.path.join(gdb, name)
    log("{}: mosaicking {} tile(s)...".format(name, len(tiles)))
    arcpy.management.MosaicToNewRaster(";".join(tiles), gdb, name, SR_UTM, ptype,
                                       None, 1, "LAST", "FIRST")
    arcpy.management.SetRasterProperties(out, nodata="1 {}".format(nodata))
    arcpy.management.CalculateStatistics(out)
    if key == "transition":
        arcpy.management.BuildRasterAttributeTable(out, "Overwrite")
    ras_paths[key] = out

# ----------------------------------------------------------------------------
# 2. Water-extent polygons: dissolve by year, project, add area
# ----------------------------------------------------------------------------
epochs_fc = None
shps = find_files("LakeChad_water_extent_epochs", ".shp")
if shps:
    shp = shps[0]
    fields = {f.name.lower(): f.name for f in arcpy.ListFields(shp)}
    year_f = fields.get("year")
    src_f = fields.get("source")
    dissolve_fields = [f for f in (year_f, src_f) if f]
    log("Dissolving water polygons by {} (this can take a few minutes)...".format(dissolve_fields))
    tmp = os.path.join(gdb, "epochs_dissolved_wgs84")
    arcpy.analysis.PairwiseDissolve(shp, tmp, dissolve_fields)
    projected = os.path.join(gdb, "water_by_year")
    arcpy.management.Project(tmp, projected, SR_UTM)
    arcpy.management.Delete(tmp)
    # Generalise into clean shorelines: merge pieces < 2 km apart, drop specks/holes < 5 km2, per year
    log("Generalising shorelines (Aggregate Polygons, 2 km; needs a Standard/Advanced licence)...")
    try:
        agg = os.path.join(gdb, "water_shoreline")
        arcpy.cartography.AggregatePolygons(projected, agg, "2 Kilometers", "5 SquareKilometers",
                                            "5 SquareKilometers", "NON_ORTHOGONAL", None, None, year_f)
        epochs_fc = os.path.join(gdb, "water_shoreline_smooth")
        arcpy.cartography.SmoothPolygon(agg, epochs_fc, "PAEK", "1 Kilometers")
    except Exception as e:
        log("  Aggregate/Smooth skipped ({}); using the un-generalised polygons.".format(e))
        epochs_fc = projected
    arcpy.management.CalculateGeometryAttributes(epochs_fc, [["area_km2", "AREA"]],
                                                 area_unit="SQUARE_KILOMETERS")
    # make a clean integer year field for symbology and labels
    arcpy.management.CalculateField(epochs_fc, "map_year", "int(!{}!)".format(year_f),
                                    "PYTHON3", field_type="SHORT")
    with arcpy.da.SearchCursor(epochs_fc, ["map_year", "area_km2"], sql_clause=(None, "ORDER BY map_year")) as cur:
        for yr, a in cur:
            log("  Water extent {}: {:,.1f} km2 (shoreline polygons)".format(yr, a))
else:
    log("WARNING: LakeChad_water_extent_epochs.shp not found - skipping the epochs map.")

# ----------------------------------------------------------------------------
# 3. CSV tables into the geodatabase
# ----------------------------------------------------------------------------
for prefix, name in (("LakeChad_annual_water_area", "annual_water_area_1985_2021"),
                     ("LakeChad_water_area_2025_landsat", "water_area_2025_landsat")):
    csvs = find_files(prefix, ".csv")
    if not csvs:
        log("WARNING: {} .csv not found.".format(prefix))
        continue
    out_tbl = os.path.join(gdb, name)
    try:
        arcpy.conversion.ExportTable(csvs[0], out_tbl)
    except Exception:
        arcpy.conversion.TableToTable(csvs[0], gdb, name)
    log("Table imported: " + name)

# ----------------------------------------------------------------------------
# 4. Symbology helpers
# ----------------------------------------------------------------------------
aprx = arcpy.mp.ArcGISProject("CURRENT")


def first_ramp(names):
    for n in names:
        r = aprx.listColorRamps(n)
        if r:
            return r[0]
    return None


def style_stretch(lyr, ramp_names):
    sym = lyr.symbology
    sym.updateColorizer("RasterStretchColorizer")
    sym.colorizer.stretchType = "MinimumMaximum"
    ramp = first_ramp(ramp_names)
    if ramp:
        sym.colorizer.colorRamp = ramp
    lyr.symbology = sym


JRC_TRANSITION = {
    1: ("Permanent", "0000ff"), 2: ("New permanent", "22b14c"), 3: ("Lost permanent", "d1102d"),
    4: ("Seasonal", "99d9ea"), 5: ("New seasonal", "b5e61d"), 6: ("Lost seasonal", "e6a1aa"),
    7: ("Seasonal to permanent", "ff7f27"), 8: ("Permanent to seasonal", "ffc90e"),
    9: ("Ephemeral permanent", "7f7f7f"), 10: ("Ephemeral seasonal", "c3c3c3"),
}


def style_transition(lyr):
    sym = lyr.symbology
    sym.updateColorizer("RasterUniqueValueColorizer")
    sym.colorizer.field = "Value"
    for grp in sym.colorizer.groups:
        for itm in grp.items:
            v = int(float(itm.values[0]))
            if v in JRC_TRANSITION:
                itm.label, colour = JRC_TRANSITION[v]
                itm.color = hex_rgb(colour)
    lyr.symbology = sym


def style_frequency(lyr):
    """3 classes matching the GEE analysis: <25 % (transparent), seasonal, permanent."""
    sym = lyr.symbology
    sym.updateColorizer("RasterClassifyColorizer")
    c = sym.colorizer
    c.classificationField = "Value"
    c.breakCount = 3
    breaks = [(0.25, "Rarely wet (< 25 %)", hex_rgb("ffffff", 0)),
              (0.75, "Seasonal water (25-75 %)", hex_rgb("7fcdbb")),
              (1.0, "Permanent water (>= 75 %)", hex_rgb("0c2c84"))]
    for brk, (ub, label, colour) in zip(c.classBreaks, breaks):
        brk.upperBound = ub
        brk.label = label
        brk.color = colour
    lyr.symbology = sym


EPOCH_COLOURS = {1985: "08306b", 2000: "2171b5", 2010: "6baed6", 2021: "9ecae1", 2025: "f16913"}


def style_epochs(lyr):
    sym = lyr.symbology
    sym.updateRenderer("UniqueValueRenderer")
    sym.renderer.fields = ["map_year"]
    for grp in sym.renderer.groups:
        for itm in grp.items:
            yr = int(float(itm.values[0][0]))
            colour = EPOCH_COLOURS.get(yr, "999999")
            itm.symbol.color = hex_rgb(colour, 0)        # outline only, no fill
            itm.symbol.outlineColor = hex_rgb(colour, 100)
            itm.symbol.outlineWidth = 2.0 if yr == 2025 else 1.5
            itm.label = "{} ({})".format(yr, "Landsat MNDWI" if yr == 2025 else "JRC GSW")
    lyr.symbology = sym


# ----------------------------------------------------------------------------
# 5. Maps and layouts
# ----------------------------------------------------------------------------
study_poly = arcpy.Polygon(arcpy.Array([arcpy.Point(STUDY_LL[0], STUDY_LL[1]),
                                        arcpy.Point(STUDY_LL[0], STUDY_LL[3]),
                                        arcpy.Point(STUDY_LL[2], STUDY_LL[3]),
                                        arcpy.Point(STUDY_LL[2], STUDY_LL[1])]), SR_WGS)
study_ext = study_poly.densify("DISTANCE", 0.05, 0.05).projectAs(SR_UTM).extent

CREDITS = ("Data: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016); "
           "USGS Landsat 8/9 Collection 2 Level-2. Processed in Google Earth Engine. "
           "Projection: WGS 84 / UTM zone 33N (EPSG:32633), 30 m.\n"
           "Map: {} | {}".format(AUTHOR, MAP_DATE))

PAGE_W, PAGE_H = 11.69, 8.27   # A4 landscape, inches


def style_item(cls, names):
    for n in names:
        items = aprx.listStyleItems("ArcGIS 2D", cls, n)
        if items:
            return items[0]
    return None


def add_text(lyt, x, y, text, size, bold=False):
    try:
        el = aprx.createTextElement(lyt, arcpy.Point(x, y), "POINT", text, size,
                                    "Arial", "Bold" if bold else "Regular")
        return el
    except Exception as e:
        log("  (text element skipped: {})".format(e))


def remove_old(name):
    for m in aprx.listMaps(name):
        aprx.deleteItem(m)
    for l in aprx.listLayouts(name):
        aprx.deleteItem(l)


def build(name, title, subtitle, note, add_and_style):
    remove_old(name)
    m = aprx.createMap(name, "MAP")
    m.spatialReference = SR_UTM
    try:
        m.addBasemap(BASEMAP)
    except Exception as e:
        log("  (basemap not added - sign in to ArcGIS Online to get it: {})".format(e))
    add_and_style(m)

    lyt = aprx.createLayout(PAGE_W, PAGE_H, "INCH", name)
    mf = lyt.createMapFrame(arcpy.Extent(0.35, 0.95, 8.55, 7.35), m, "Main map")
    mf.camera.setExtent(study_ext)

    add_text(lyt, 0.35, 7.95, title, 22, bold=True)
    add_text(lyt, 0.35, 7.55, subtitle, 12)
    add_text(lyt, 0.35, 0.25, CREDITS, 7)
    if note:
        add_text(lyt, 8.8, 1.9, note, 8)

    try:
        leg = lyt.createMapSurroundElement(arcpy.Point(8.8, 7.3), "LEGEND", mf, None, "Legend")
        leg.elementPositionX, leg.elementPositionY = 8.8, 7.3 - leg.elementHeight
    except Exception as e:
        log("  (legend skipped: {})".format(e))
    try:
        na = style_item("NORTH_ARROW", ["ArcGIS North 1", "ArcGIS North 3"])
        lyt.createMapSurroundElement(arcpy.Point(10.6, 2.6), "NORTH_ARROW", mf, na, "North Arrow")
    except Exception as e:
        log("  (north arrow skipped: {})".format(e))
    try:
        sb = style_item("SCALE_BAR", ["Alternating Scale Bar 1", "Scale Line 1"])
        lyt.createMapSurroundElement(arcpy.Point(0.5, 1.05), "SCALE_BAR", mf, sb, "Scale Bar")
    except Exception as e:
        log("  (scale bar skipped: {})".format(e))

    pdf = os.path.join(EXPORT_DIR, name + ".pdf")
    png = os.path.join(EXPORT_DIR, name + ".png")
    lyt.exportToPDF(pdf, resolution=300)
    lyt.exportToPNG(png, resolution=200)
    log("Layout exported: " + pdf)


def add_occurrence(m):
    lyr = m.addDataFromPath(ras_paths["occurrence"])
    lyr.name = "Water occurrence 1984-2021 (%)"
    style_stretch(lyr, ["Yellow-Green-Blue (Continuous)", "Blues (Continuous)", "Blues"])


def add_transition(m):
    lyr = m.addDataFromPath(ras_paths["transition"])
    lyr.name = "Surface water transition 1984-2021"
    style_transition(lyr)


def add_epochs(m):
    lyr = m.addDataFromPath(epochs_fc)
    lyr.name = "Water extent by year"
    style_epochs(lyr)


def add_frequency(m):
    lyr = m.addDataFromPath(ras_paths["frequency"])
    lyr.name = "Landsat 8/9 water frequency 2025"
    style_frequency(lyr)


if "occurrence" in ras_paths:
    build("LakeChad_01_Occurrence", "Lake Chad: How Often Is There Water?",
          "Share of months with surface water, 1984-2021 (JRC Global Surface Water)",
          None, add_occurrence)
if "transition" in ras_paths:
    build("LakeChad_02_Transition", "Lake Chad: Where Water Was Gained and Lost",
          "Surface water transition classes, first year vs last year, 1984-2021",
          None, add_transition)
if epochs_fc:
    build("LakeChad_03_Shoreline_Epochs", "Lake Chad's Shifting Shoreline",
          "Water extent in 1985, 2000, 2010, 2021 (JRC) and 2025 (Landsat 8/9)",
          "Note: 1985 has large data gaps in JRC.\n2025 uses a different method\n(MNDWI frequency) and may miss\nreed-covered water.", add_epochs)
if "frequency" in ras_paths:
    build("LakeChad_04_WaterFrequency_2025", "Lake Chad in 2025",
          "Share of clear Landsat 8/9 observations classed as water (MNDWI > 0)",
          "Method differs from JRC; MNDWI\nmay miss water under reeds\nand floating vegetation.", add_frequency)

aprx.save()
log("\nDone. Open the Catalog pane > Layouts to see the 4 maps. Exports: " + EXPORT_DIR)
