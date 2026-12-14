# -*- coding: utf-8 -*-
"""
FireBelt_ArcGISPro_MapBuilder.py
Map Gallery G1-4 - The Fire Belt of Nigeria, 2001-2025:
turns the Google Earth Engine exports into 4 finished ArcGIS Pro layouts.

What it does
  1. Finds the GEE exports anywhere inside DATA_DIR (the Drive folder you unzipped).
  2. Copies the state shapefile into a file geodatabase and dissolves a Nigeria outline.
  3. Clips both rasters to Nigeria, sets 0 (no burn) as NoData, builds statistics.
  4. Builds 3 styled maps + 1 chart page as A4-landscape layouts (title, subtitle, legend,
     north arrow, scale bar, degree labels on all four sides of the map, key-figure note,
     data credits).
  5. Exports every layout to PDF (300 dpi) and PNG (200 dpi) in DATA_DIR\\Map_Exports.

Run it INSIDE ArcGIS Pro 3.0 or later (Python window or a Notebook) with a project open.
Only edit the DATA_DIR line below. Re-running is safe: it rebuilds its own maps and layouts.
"""

import os
import arcpy

# ============================ EDIT THIS ONE LINE ============================
DATA_DIR = r"C:\GIS\GEE_MapGallery_04_FireBelt"   # folder you unzipped from Google Drive
# ============================================================================

AUTHOR = "Progress Peter Akpan"
MAP_DATE = "April 2026"
BASEMAP = "Light Gray Canvas"          # needs Esri sign-in; the maps still build without it
GDB_NAME = "FireBelt_MapGallery.gdb"
EXPORT_DIR = os.path.join(DATA_DIR, "Map_Exports")
SR = arcpy.SpatialReference(32632)     # WGS 1984 UTM Zone 32N
FONT = "Arial"

MODIS_SRC = ("Data: MODIS MCD64A1 v6.1 burned area (500 m), NASA LP DAAC, processed in Google Earth Engine. "
             "Boundaries: FAO GAUL 2015 (level 1).")
CREDIT = "Map: {} | {} | Projection: WGS 1984 UTM Zone 32N".format(AUTHOR, MAP_DATE)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_COLS = ["#a50026", "#7b3294", "#c2a5cf", "#d9d0c1", "#c3ccd1", "#a9c3d6", "#8db5d3", "#6fa3cb",
              "#4f86b8", "#ffe08a", "#fdae61", "#f46d43"]

# (upper bound, label, colour) for each class; the last upper bound is replaced by the data maximum
FREQ_CLASSES = [(2, "1-2 years", "#ffffb2"), (5, "3-5 years", "#fed976"), (9, "6-9 years", "#feb24c"),
                (14, "10-14 years", "#fd8d3c"), (19, "15-19 years", "#e31a1c"), (25, "20-25 years", "#800026")]
PCT_CLASSES = [(1, "Under 1%", "#fff5eb"), (5, "1-5%", "#fdd0a2"), (10, "5-10%", "#fd8d3c"),
               (15, "10-15%", "#d94801"), (100, "15-20%", "#7f2704")]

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


def unique_months(lyr):
    sym = lyr.symbology
    sym.updateColorizer("RasterUniqueValueColorizer")
    c = sym.colorizer
    c.field = "Value"
    for grp in c.groups:
        grp.heading = "Peak month"
        for itm in grp.items:
            v = int(float(itm.values[0]))
            if 1 <= v <= 12:
                itm.label = MONTHS[v - 1]
                itm.color = rgb(MONTH_COLS[v - 1])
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

FIRE_STATES = os.path.join(GDB, "fire_by_state")
NIGERIA = os.path.join(GDB, "nigeria_outline")
arcpy.management.CopyFeatures(find("burned_by_state.shp"), FIRE_STATES)
arcpy.management.Dissolve(FIRE_STATES, NIGERIA)
log("States copied, Nigeria outline dissolved.")

clip_rect = "{0.XMin} {0.YMin} {0.XMax} {0.YMax}".format(arcpy.Describe(NIGERIA).extent)


def clip_raster(tif, out_name, nodata):
    out = os.path.join(GDB, out_name)
    arcpy.management.Clip(find(tif), clip_rect, out, NIGERIA, nodata, "ClippingGeometry", "NO_MAINTAIN_EXTENT")
    arcpy.management.CalculateStatistics(out)
    log("Raster ready: " + out_name)
    return out


R_FREQ = clip_raster("burn_frequency.tif", "burn_frequency", "0")
R_MONTH = clip_raster("peak_burn_month.tif", "peak_burn_month", "0")
arcpy.management.BuildRasterAttributeTable(R_MONTH, "Overwrite")

YEAR_CSV = find("burned_by_year.csv")

OUTLINES = ["Nigeria outline", "State boundaries", "World Light Gray Base", "World Light Gray Reference",
            "Light Gray Base", "Light Gray Reference"]


def raster_map(name, title, subtitle, note, source, raster, layer_name, styler, land_fill):
    log("Building " + name)
    m = new_map(name)
    hide = list(OUTLINES)
    if land_fill:
        land = add(m, NIGERIA, "No burn detected")
        simple_fill(land, "#e9e7e2", "#e9e7e2", 0)
    lyr = add(m, raster, layer_name)
    styler(lyr)
    sb = add(m, FIRE_STATES, "State boundaries")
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
# 4. the four G1-4 layouts
# ----------------------------------------------------------------------------
lo, hi = raster_range(R_FREQ)
raster_map("G1-4_Map1_Burn_Frequency", "The Fire Belt of Nigeria",
           "How often the land burned, 2001-2025: number of years with a burn detected",
           "Nigeria averaged 78,728 km² of burned land per year. The belt runs across the Guinea and Sudan "
           "savanna, from Kwara and Niger to Borno and Taraba. Densely farmed Kano, Katsina and Jigawa, and "
           "the coastal south, burn least.",
           MODIS_SRC, R_FREQ, "Years burned (of 25)",
           lambda l: classify_raster(l, fit_classes(FREQ_CLASSES, lo, hi)), land_fill=True)

raster_map("G1-4_Map2_Peak_Burn_Month", "When Nigeria Burns",
           "Peak burn month, 2001-2025: the calendar month with the most burn detections",
           "January is the peak month on 50.7% of burned land; December to February together cover 81.6%. "
           "Burning follows the harmattan dry season. The far northeast peaks earliest, in October-November.",
           MODIS_SRC, R_MONTH, "Peak month", unique_months, land_fill=True)

choropleth_map("G1-4_Map3_State_Percent_Burned", "Which States Burn Most",
               "Average share of each state burned per year, 2001-2025 (%)",
               "Niger burns the most: 19.1% of its area each year (13,552 km²). Benue (16.0%), Borno (13.7%) "
               "and Enugu (13.6%) follow. Coastal states such as Bayelsa, Akwa Ibom and Lagos burn under 1%.",
               MODIS_SRC, FIRE_STATES, "pct_yr", PCT_CLASSES, "Share burned per year",
               "$feature.ADM1_NAME + TextFormatting.NewLine + Text($feature.pct_yr, '#0.0') + '%'")

# Map 4: chart layout (matplotlib ships with ArcGIS Pro's Python)
log("Building G1-4_Map4_Burned_Area_Trend")
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

years, km2 = [], []
with open(YEAR_CSV, newline="") as f:
    for row in csv.DictReader(f):
        years.append(int(float(row["year"])))
        km2.append(float(row["burned_km2"]))
states_km2 = sorted([(r[0], r[1]) for r in arcpy.da.SearchCursor(FIRE_STATES, ["ADM1_NAME", "mean_km2"])],
                    key=lambda t: t[1])[-10:]
mean = sum(km2) / len(km2)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.9, 5.6), dpi=300, gridspec_kw={"width_ratios": [2, 1]})
a1.bar(years, [v / 1000 for v in km2], color=["#b30000" if v == max(km2) else "#e8743b" for v in km2], width=0.75)
a1.axhline(mean / 1000, color="#1f2a33", lw=0.9, ls="--")
a1.text(2012.5, mean / 1000 + 1.5, "25-yr average: {:,.0f} km\u00b2".format(mean), ha="center", fontsize=8.5)
a1.set_ylabel("Burned area (thousand km\u00b2)")
a1.set_xticks(range(2001, 2026, 2))
a1.spines[["top", "right"]].set_visible(False)
a2.barh([s[0] for s in states_km2], [s[1] / 1000 for s in states_km2], color="#d94801", height=0.65)
for i, s in enumerate(states_km2):
    a2.text(s[1] / 1000 + 0.2, i, "{:,.0f}".format(s[1]), va="center", fontsize=8)
a2.set_xlabel("Average burned area per year (thousand km\u00b2)")
a2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
chart_png = os.path.join(EXPORT_DIR, "burned_area_chart.png")
fig.savefig(chart_png)
plt.close(fig)

name = "G1-4_Map4_Burned_Area_Trend"
fresh(name)
lyt = aprx.createLayout(297, 210, "MILLIMETER", name)
text(lyt, arcpy.Point(10, 192), "Is Nigeria Burning Less?", 22, "Bold", name="Title")
text(lyt, arcpy.Point(10, 184), "Burned area per year, 2001-2025 (km²), and the ten states with the most "
     "burned land per year", 11, name="Subtitle")
aprx.createPictureElement(lyt, rect(10, 30, 287, 175), chart_png, "Chart", True)
text(lyt, rect(10, 14, 287, 28), "Burned area fell from an average of 105,283 km² a year in 2001-2007 to "
     "67,295 km² a year in 2009-2025. 2005 was the peak year (131,526 km²); 2025 recorded 61,603 km².\n" +
     MODIS_SRC + "  " + CREDIT.replace("Map:", "Chart:"), 8, ttype="PARAGRAPH", name="Notes")
export(lyt, name)

aprx.save()
log("Done. 4 layouts are in the Catalog pane under Layouts; PDFs and PNGs are in " + EXPORT_DIR)
