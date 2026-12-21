# -*- coding: utf-8 -*-
"""
Rainfall_ArcGISPro_MapBuilder.py
Map Gallery G1-5 - Rainfall Gradient and Anomaly, Nigeria (1991-2020 normal vs 2025):
turns the Google Earth Engine exports into 4 finished ArcGIS Pro layouts.

What it does
  1. Finds the GEE exports anywhere inside DATA_DIR (the Drive folder you unzipped).
  2. Copies the state shapefile into a file geodatabase and dissolves a Nigeria outline.
  3. Clips the three rainfall rasters to Nigeria, sets NoData, builds statistics.
  4. Builds 4 styled maps as A4-landscape layouts (title, subtitle, legend, north arrow,
     scale bar, degree labels on all four sides of the map, key-figure note, data credits).
  5. Exports every layout to PDF (300 dpi) and PNG (200 dpi) in DATA_DIR\\Map_Exports.

Run it INSIDE ArcGIS Pro 3.0 or later (Python window or a Notebook) with a project open.
Only edit the DATA_DIR line below. Re-running is safe: it rebuilds its own maps and layouts.
"""

import os
import arcpy

# ============================ EDIT THIS ONE LINE ============================
DATA_DIR = r"C:\GIS\GEE_MapGallery_05_Rainfall"   # folder you unzipped from Google Drive
# ============================================================================

AUTHOR = "Progress Peter Akpan"
MAP_DATE = "April 2026"
BASEMAP = "Light Gray Canvas"          # needs Esri sign-in; the maps still build without it
GDB_NAME = "Rainfall_MapGallery.gdb"
EXPORT_DIR = os.path.join(DATA_DIR, "Map_Exports")
SR = arcpy.SpatialReference(32632)     # WGS 1984 UTM Zone 32N
FONT = "Arial"

CHIRPS_SRC = ("Data: CHIRPS v2.0 daily rainfall (0.05 deg), UCSB Climate Hazards Center, processed in Google "
              "Earth Engine. Boundaries: FAO GAUL 2015 (level 1).")
CREDIT = "Map: {} | {} | Projection: WGS 1984 UTM Zone 32N".format(AUTHOR, MAP_DATE)

# (upper bound, label, colour) for each class; the last upper bound is replaced by the data maximum
RAIN_CLASSES = [(500, "Under 500", "#f7fbff"), (750, "500-750", "#deebf7"), (1000, "750-1,000", "#c6dbef"),
                (1250, "1,000-1,250", "#9ecae1"), (1500, "1,250-1,500", "#6baed6"),
                (2000, "1,500-2,000", "#4292c6"), (2500, "2,000-2,500", "#2171b5"),
                (3000, "2,500-3,000", "#08519c"), (1e9, "Over 3,000", "#08306b")]
ANOM_CLASSES = [(-20, "Over 20% drier", "#8c510a"), (-10, "10-20% drier", "#d8b365"),
                (-5, "5-10% drier", "#f6e8c3"), (5, "Near normal (+/-5%)", "#f5f5f5"),
                (10, "5-10% wetter", "#c7eae5"), (20, "10-20% wetter", "#5ab4ac"),
                (1e9, "Over 20% wetter", "#01665e")]

arcpy.env.overwriteOutput = True


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def log(msg):
    print(msg)
    try:
        arcpy.AddMessage(msg)
    except Exception:
        pass


def rgb(hex_colour, alpha=100):
    h = hex_colour.lstrip("#")
    return {"RGB": [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha]}


def find(filename):
    """Return the path of filename anywhere under DATA_DIR (newest copy if there are several)."""
    hits = []
    for root, _dirs, files in os.walk(DATA_DIR):
        if "Map_Exports" in root or root.endswith(".gdb"):
            continue
        for f in files:
            if f.lower() == filename.lower():
                hits.append(os.path.join(root, f))
    if not hits:
        raise FileNotFoundError("Could not find {} under {}. Check DATA_DIR and that the Drive "
                                "folder is unzipped there.".format(filename, DATA_DIR))
    hits.sort(key=os.path.getmtime, reverse=True)
    return hits[0]


def rect(xmin, ymin, xmax, ymax):
    pts = [arcpy.Point(xmin, ymin), arcpy.Point(xmin, ymax), arcpy.Point(xmax, ymax),
           arcpy.Point(xmax, ymin), arcpy.Point(xmin, ymin)]
    return arcpy.Polygon(arcpy.Array(pts))


def fit_classes(classes, vmin, vmax):
    """Keep only classes that overlap the data range; last upper bound = data maximum."""
    kept, lower = [], -1e12
    for upper, label, colour in classes:
        if lower < vmax and upper > vmin:
            kept.append([upper, label, colour])
        lower = upper
    kept[-1][0] = vmax
    return kept


def raster_range(ras):
    lo = float(arcpy.management.GetRasterProperties(ras, "MINIMUM").getOutput(0).replace(",", "."))
    hi = float(arcpy.management.GetRasterProperties(ras, "MAXIMUM").getOutput(0).replace(",", "."))
    return lo, hi


def field_range(fc, field):
    vals = [r[0] for r in arcpy.da.SearchCursor(fc, [field]) if r[0] is not None]
    return min(vals), max(vals)


def style_item(cls, preferred):
    for name in preferred:
        items = aprx.listStyleItems("ArcGIS 2D", cls, name)
        if items:
            return items[0]
    items = aprx.listStyleItems("ArcGIS 2D", cls)
    return items[0] if items else None


# ----------------------------------------------------------------------------
# symbology
# ----------------------------------------------------------------------------
def classify_raster(lyr, classes):
    sym = lyr.symbology
    sym.updateColorizer("RasterClassifyColorizer")
    c = sym.colorizer
    c.classificationField = "Value"
    c.breakCount = len(classes)
    for brk, (upper, label, colour) in zip(c.classBreaks, classes):
        brk.upperBound = upper
        brk.label = label
        brk.color = rgb(colour)
    lyr.symbology = sym


def graduated(lyr, field, classes):
    sym = lyr.symbology
    sym.updateRenderer("GraduatedColorsRenderer")
    r = sym.renderer
    r.classificationField = field
    r.breakCount = len(classes)
    for brk, (upper, label, colour) in zip(r.classBreaks, classes):
        brk.upperBound = upper
        brk.label = label
        brk.symbol.color = rgb(colour)
        brk.symbol.outlineColor = rgb("#5b6770")
        brk.symbol.size = 0.4
    lyr.symbology = sym


def simple_fill(lyr, fill_hex, outline_hex, width, fill_alpha=100):
    sym = lyr.symbology
    sym.renderer.symbol.color = rgb(fill_hex, fill_alpha)
    sym.renderer.symbol.outlineColor = rgb(outline_hex)
    sym.renderer.symbol.size = width
    lyr.symbology = sym


def label_states(lyr, arcade, size=6.5):
    lyr.showLabels = True
    lc = lyr.listLabelClasses()[0]
    lc.expressionEngine = "Arcade"
    lc.expression = arcade
    lc.visible = True
    try:
        cim = lyr.getDefinition("V3")
        cim.labelClasses[0].textSymbol.symbol.height = size
        lyr.setDefinition(cim)
    except Exception as e:
        log("   (label size left at default: {})".format(e))


# ----------------------------------------------------------------------------
# layout
# ----------------------------------------------------------------------------
def fresh(name):
    for m in aprx.listMaps(name):
        aprx.deleteItem(m)
    for l in aprx.listLayouts(name):
        aprx.deleteItem(l)


def new_map(name):
    fresh(name)
    m = aprx.createMap(name, "MAP")
    m.spatialReference = SR
    try:
        m.addBasemap(BASEMAP)
    except Exception as e:
        log("   (basemap skipped: {})".format(e))
    return m


def add(m, path, name):
    lyr = m.addDataFromPath(path)
    lyr.name = name
    return lyr


def text(lyt, geom, txt, size, style="Regular", ttype="POINT", name=None):
    return aprx.createTextElement(lyt, geom, ttype, txt, size, FONT, style, name=name)


def add_graticule(lyt, mf):
    """Latitude/longitude labels (4 deg E, 5 deg N ...) on all four sides of the map frame, every 2 degrees."""
    try:
        style = style_item("GRID", ["Black Horizontal Label Graticule", "Gray Horizontal Label Graticule",
                                    "Black Vertical Label Graticule"])
        lyt.createMapSurroundElement(rect(18, 18, 190, 172), "GRID", mf, style, "Graticule")
    except Exception as e:
        log("   (graticule: {} - add it by hand: Insert > Grid)".format(e))
        return
    # 2-degree interval, faint lines (labels and ticks stay dark)
    try:
        cim = mf.getDefinition("V3")
        for grid in cim.grids:
            for gl in grid.gridLines:
                try:
                    gl.pattern.interval = 2
                    gl.pattern.offset = 0
                except Exception:
                    pass
                try:
                    lyr0 = gl.symbol.symbol.symbolLayers[0]
                    lyr0.color.values = [190, 190, 190, 60]
                    lyr0.width = 0.3
                except Exception:
                    pass
        mf.setDefinition(cim)
    except Exception as e:
        log("   (graticule interval left at default: {})".format(e))


def build_layout(m, name, title, subtitle, note, source, hide_in_legend):
    lyt = aprx.createLayout(297, 210, "MILLIMETER", name)
    text(lyt, arcpy.Point(10, 192), title, 22, "Bold", name="Title")
    text(lyt, arcpy.Point(10, 184), subtitle, 11, name="Subtitle")  # map frame starts below the top labels
    mf = lyt.createMapFrame(rect(18, 18, 190, 172), m, "Map Frame")
    try:
        mf.camera.setExtent(arcpy.Describe(NIGERIA).extent.projectAs(SR))
        mf.camera.scale = mf.camera.scale * 1.04
    except Exception as e:
        log("   (zoom: {})".format(e))
    add_graticule(lyt, mf)
    try:
        leg = lyt.createMapSurroundElement(rect(203, 100, 290, 177), "LEGEND", mf,
                                           style_item("LEGEND", ["Legend 1"]), "Legend")
        cim = leg.getDefinition("V3")
        cim.items = [i for i in cim.items if i.name not in hide_in_legend]
        leg.setDefinition(cim)
    except Exception as e:
        log("   (legend: {})".format(e))
    try:
        lyt.createMapSurroundElement(rect(176, 148, 186, 168), "NORTH_ARROW", mf,
                                     style_item("NORTH_ARROW", ["ArcGIS North 3", "ArcGIS North 1"]),
                                     "North Arrow")
    except Exception as e:
        log("   (north arrow: {})".format(e))
    try:
        lyt.createMapSurroundElement(rect(22, 21, 88, 30), "SCALE_BAR", mf,
                                     style_item("SCALE_BAR", ["Alternating Scale Bar 1 Metric",
                                                              "Scale Line 1 Metric"]), "Scale Bar")
    except Exception as e:
        log("   (scale bar: {})".format(e))
    text(lyt, rect(203, 52, 290, 96), note, 9, ttype="PARAGRAPH", name="Key figures")
    text(lyt, rect(203, 12, 290, 40), source + "\n\n" + CREDIT, 6.5, ttype="PARAGRAPH", name="Credits")
    return lyt


def export(lyt, name):
    pdf = os.path.join(EXPORT_DIR, name + ".pdf")
    png = os.path.join(EXPORT_DIR, name + ".png")
    lyt.exportToPDF(pdf, resolution=300)
    lyt.exportToPNG(png, resolution=200)
    log("   exported {}.pdf and .png".format(name))


# ----------------------------------------------------------------------------
# 1-3. prepare data
# ----------------------------------------------------------------------------
aprx = arcpy.mp.ArcGISProject("CURRENT")
os.makedirs(EXPORT_DIR, exist_ok=True)
GDB = os.path.join(DATA_DIR, GDB_NAME)
if not arcpy.Exists(GDB):
    arcpy.management.CreateFileGDB(DATA_DIR, GDB_NAME)
log("Geodatabase: " + GDB)

RAIN_STATES = os.path.join(GDB, "rain_by_state")
NIGERIA = os.path.join(GDB, "nigeria_outline")
arcpy.management.CopyFeatures(find("rain_by_state.shp"), RAIN_STATES)
arcpy.management.Dissolve(RAIN_STATES, NIGERIA)
log("States copied, Nigeria outline dissolved.")

clip_rect = "{0.XMin} {0.YMin} {0.XMax} {0.YMax}".format(arcpy.Describe(NIGERIA).extent)


def clip_raster(tif, out_name, nodata):
    out = os.path.join(GDB, out_name)
    arcpy.management.Clip(find(tif), clip_rect, out, NIGERIA, nodata, "ClippingGeometry", "NO_MAINTAIN_EXTENT")
    arcpy.management.CalculateStatistics(out)
    log("Raster ready: " + out_name)
    return out


R_CLIM = clip_raster("rain_climatology_1991_2020.tif", "rain_climatology_1991_2020", "-9999")
R_TGT = clip_raster("rain_target_year.tif", "rain_target_year", "-9999")
R_ANOM = clip_raster("rain_anomaly_pct.tif", "rain_anomaly_pct", "-9999")

OUTLINES = ["Nigeria outline", "State boundaries", "World Light Gray Base", "World Light Gray Reference",
            "Light Gray Base", "Light Gray Reference"]


def raster_map(name, title, subtitle, note, source, raster, layer_name, styler):
    log("Building " + name)
    m = new_map(name)
    hide = list(OUTLINES)
    lyr = add(m, raster, layer_name)
    styler(lyr)
    sb = add(m, RAIN_STATES, "State boundaries")
    simple_fill(sb, "#000000", "#3d4850", 0.4, fill_alpha=0)
    ol = add(m, NIGERIA, "Nigeria outline")
    simple_fill(ol, "#000000", "#1f2a33", 1.2, fill_alpha=0)
    lyt = build_layout(m, name, title, subtitle, note, source, hide)
    export(lyt, name)


def choropleth_map(name, title, subtitle, note, source, fc, field, classes, layer_name, arcade):
    log("Building " + name)
    m = new_map(name)
    lo, hi = field_range(fc, field)
    lyr = add(m, fc, layer_name)
    graduated(lyr, field, fit_classes(classes, lo, hi))
    label_states(lyr, arcade)
    ol = add(m, NIGERIA, "Nigeria outline")
    simple_fill(ol, "#000000", "#1f2a33", 1.2, fill_alpha=0)
    lyt = build_layout(m, name, title, subtitle, note, source, OUTLINES)
    export(lyt, name)


# ----------------------------------------------------------------------------
# 4. the four G1-5 layouts
# ----------------------------------------------------------------------------
for ras, name, title, subtitle, note, lname in [
    (R_CLIM, "G1-5_Map1_Rainfall_Climatology", "Nigeria's Rainfall Gradient",
     "Average annual rainfall, 1991-2020 (mm per year)",
     "Rain falls nearly six times as heavily on the coast as in the far north: Bayelsa averages 3,135 mm a "
     "year, Yobe 554 mm. Nigeria's average is 1,233 mm.", "Rainfall (mm/yr)"),
    (R_TGT, "G1-5_Map2_Rainfall_2025", "Rainfall in 2025", "Total rainfall, January-December 2025 (mm)",
     "Nigeria averaged 1,197 mm of rain in 2025, against a 1991-2020 normal of 1,233 mm. Same classes as the "
     "normal map, so the two can be compared side by side.", "Rainfall (mm)"),
]:
    lo, hi = raster_range(ras)
    raster_map(name, title, subtitle, note, CHIRPS_SRC, ras, lname,
               lambda l, lo=lo, hi=hi: classify_raster(l, fit_classes(RAIN_CLASSES, lo, hi)))

lo, hi = raster_range(R_ANOM)
raster_map("G1-5_Map3_Rainfall_Anomaly", "A Wet North, a Dry South",
           "Rainfall anomaly 2025: % difference from the 1991-2020 average",
           "The far north was wetter than normal in 2025: Yobe +21%, Jigawa +16%, Katsina +16%. Much of the "
           "south and Middle Belt was drier: Imo -15%, Anambra -14%, Delta -13%.",
           CHIRPS_SRC, R_ANOM, "2025 vs 1991-2020",
           lambda l: classify_raster(l, fit_classes(ANOM_CLASSES, lo, hi)))

choropleth_map("G1-5_Map4_State_Anomaly", "2025 Rainfall by State",
               "Average rainfall anomaly per state, 2025 vs 1991-2020 (%)",
               "7 northern states were at least 10% wetter than normal; 9 states, mostly in the south and "
               "Middle Belt, were at least 10% drier.",
               CHIRPS_SRC, RAIN_STATES, "anom_pct", ANOM_CLASSES, "2025 vs 1991-2020",
               "$feature.ADM1_NAME + TextFormatting.NewLine + IIf($feature.anom_pct > 0, '+', '') + "
               "Text(Round($feature.anom_pct, 0), '#0') + '%'")

aprx.save()
log("Done. 4 layouts are in the Catalog pane under Layouts; PDFs and PNGs are in " + EXPORT_DIR)
