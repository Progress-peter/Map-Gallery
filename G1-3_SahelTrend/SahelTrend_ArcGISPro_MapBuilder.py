# -*- coding: utf-8 -*-
"""
SahelTrend_ArcGISPro_MapBuilder.py
MapGallery G1-3  |  Sahel greening or browning, northern Nigeria, 2001-2025

Turns the Earth Engine exports in GEE_MapGallery_03_SahelTrend into five
finished ArcGIS Pro maps (A3 landscape), then exports each to PDF and PNG.

  Map 1  Is the Sahel greening or browning?     (ndvi_slope_per_decade.tif)
  Map 2  Where the change is statistically real (trend_class.tif)
  Map 3  The baseline: mean growing-season NDVI (ndvi_mean_2001_2025.tif)
  Map 4  State scorecard                         (trend_by_state.shp + bar chart)
  Map 5  Local hotspots: greening balance by LGA (trend_by_lga.shp)

What the script does
  1. Checks that every input file is in DATA_DIR.
  2. Creates SahelTrend_MapGallery.gdb and copies the shapefiles into it.
  3. Clips the three rasters to the 10 states. This is needed because
     Earth Engine wrote masked pixels in trend_class.tif as 0 ("no trend")
     instead of NoData, so without clipping a grey box appears around the states.
  4. Adds a net_bal field to the LGAs (% greening minus % browning).
  5. Builds 5 maps + 1 locator map, styles every layer, and creates 5 layouts
     with title, legend, north arrow, scale bar, inset, findings and credits.
  6. Exports every layout to Map_Exports as PDF (300 dpi) and PNG (200 dpi).

Run it INSIDE ArcGIS Pro 3.0 or later (Python window or a Notebook) with a
project open. Only edit the DATA_DIR line. Re-running is safe: it deletes and
rebuilds its own G1-3 maps and layouts.
"""

import os
import arcpy

# ============================ EDIT THIS ONE LINE ============================
DATA_DIR = r"C:\GIS\GEE_MapGallery_03_SahelTrend"   # folder you unzipped from Google Drive
# ============================================================================

AUTHOR = "Progress Peter Akpan"
MAP_DATE = "February 2026"
BASEMAP = "Light Gray Canvas"        # needs ArcGIS sign-in; set to None to skip
FONT = "Segoe UI"
SR_MAP = arcpy.SpatialReference(102022)   # Africa Albers Equal Area Conic

GDB = os.path.join(DATA_DIR, "SahelTrend_MapGallery.gdb")
EXPORT_DIR = os.path.join(DATA_DIR, "Map_Exports")
PREFIX = "G1-3"

arcpy.env.overwriteOutput = True

# Numbers printed in the Earth Engine Console (study-area summary).
GEE_MEAN_SLOPE = 0.0119
GEE_PCT_GREEN = 38.2
GEE_PCT_BROWN = 16.4
GEE_MEAN_NDVI = 0.50

NOTES = ("MODIS MOD13Q1 v061 NDVI, 250 m, Jul-Oct means\n"
         "2001-2025 (SummaryQA <= 1). Trend: Sen's slope x 10\n"
         "(per decade). Significance: Mann-Kendall, p < 0.05.\n"
         "Pixels need >= 20 of 25 valid years.\n"
         "Boundaries: FAO GAUL 2015.")


# ---------------------------------------------------------------- helpers
def log(msg):
    print(msg)
    try:
        arcpy.AddMessage(msg)
    except Exception:
        pass


def hexrgb(h, a=100):
    h = h.lstrip("#")
    return {"RGB": [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a]}


def cim_rgb(h, a=100):
    c = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3")
    c.values = hexrgb(h, a)["RGB"]
    return c


def need(name):
    p = os.path.join(DATA_DIR, name)
    if not os.path.exists(p):
        raise FileNotFoundError("Missing input: {}  (download it from the Drive folder into {})".format(name, DATA_DIR))
    return p


def rect(x1, y1, x2, y2):
    """Page-unit polygon (mm) from lower-left and upper-right corners."""
    pts = [arcpy.Point(x1, y1), arcpy.Point(x1, y2), arcpy.Point(x2, y2), arcpy.Point(x2, y1), arcpy.Point(x1, y1)]
    return arcpy.Polygon(arcpy.Array(pts))


# Class schemes (same as the preview images)
SL_BREAKS = [-0.04, -0.02, -0.01, 0.01, 0.02, 0.04, 1.0]
SL_COLS = ["#8c510a", "#d8b365", "#f1dfb6", "#f4f2ea", "#c7eae5", "#5ab4ac", "#01665e"]
SL_LABS = ["< -0.04  strong browning", "-0.04 to -0.02", "-0.02 to -0.01", "-0.01 to +0.01  stable",
           "+0.01 to +0.02", "+0.02 to +0.04", "> +0.04  strong greening"]

CL_BREAKS = [-0.5, 0.5, 1.5]
CL_COLS = ["#a6611a", "#e9e5da", "#1a9641"]
CL_LABS = ["Significant browning ({:.1f}% of area)".format(GEE_PCT_BROWN), "No significant trend",
           "Significant greening ({:.1f}% of area)".format(GEE_PCT_GREEN)]

MN_BREAKS = [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 1.0]
MN_COLS = ["#c8a46a", "#dcc98e", "#e8e3a2", "#b9d98a", "#78bf6a", "#35944a", "#0d6a33"]
MN_LABS = ["< 0.20  sparse / bare", "0.20 - 0.30", "0.30 - 0.40", "0.40 - 0.50", "0.50 - 0.60",
           "0.60 - 0.70", "> 0.70  dense vegetation"]

NET_BREAKS = [-40, -20, -5, 5, 20, 40, 101]
NET_LABS = ["< -40 pts  mostly browning", "-40 to -20", "-20 to -5", "-5 to +5  balanced",
            "+5 to +20", "+20 to +40", "> +40 pts  mostly greening"]


# ---------------------------------------------------------------- symbology
def classify_raster(lyr, breaks, colors, labels):
    sym = lyr.symbology
    sym.updateColorizer("RasterClassifyColorizer")
    sym.colorizer.classificationField = "Value"
    try:
        sym.colorizer.classificationMethod = "ManualInterval"
    except Exception:
        pass
    sym.colorizer.breakCount = len(colors)
    lyr.symbology = sym
    sym = lyr.symbology
    for brk, ub, c, lab in zip(sym.colorizer.classBreaks, breaks, colors, labels):
        brk.upperBound = ub
        brk.label = lab
        brk.color = hexrgb(c)
    lyr.symbology = sym


def graduated(lyr, field, breaks, colors, labels, outline="#ffffff", width=0.3):
    sym = lyr.symbology
    sym.updateRenderer("GraduatedColorsRenderer")
    sym.renderer.classificationField = field
    try:
        sym.renderer.classificationMethod = "ManualInterval"
    except Exception:
        pass
    sym.renderer.breakCount = len(colors)
    lyr.symbology = sym
    sym = lyr.symbology
    for brk, ub, c, lab in zip(sym.renderer.classBreaks, breaks, colors, labels):
        brk.upperBound = ub
        brk.label = lab
        brk.symbol.color = hexrgb(c)
        brk.symbol.outlineColor = hexrgb(outline)
        brk.symbol.outlineWidth = width
    lyr.symbology = sym


def simple_fill(lyr, fill, outline, width, fill_alpha=100):
    sym = lyr.symbology
    sym.updateRenderer("SimpleRenderer")
    sym.renderer.symbol.color = hexrgb(fill, fill_alpha)
    sym.renderer.symbol.outlineColor = hexrgb(outline)
    sym.renderer.symbol.outlineWidth = width
    lyr.symbology = sym


def label(lyr, arcade, size=9, bold=True):
    lyr.showLabels = True
    lc = lyr.listLabelClasses()[0]
    lc.expressionEngine = "Arcade"
    lc.expression = arcade
    lc.visible = True
    try:
        cim = lyr.getDefinition("V3")
        ts = cim.labelClasses[0].textSymbol.symbol
        ts.height = size
        ts.fontFamilyName = FONT
        ts.fontStyleName = "Bold" if bold else "Regular"
        halo = arcpy.cim.CreateCIMObjectFromClassName("CIMPolygonSymbol", "V3")
        fill = arcpy.cim.CreateCIMObjectFromClassName("CIMSolidFill", "V3")
        fill.color = cim_rgb("#ffffff")
        halo.symbolLayers = [fill]
        ts.haloSymbol = halo
        ts.haloSize = 1.2
        lyr.setDefinition(cim)
    except Exception as e:
        log("   (label halo skipped: {})".format(e))


# ---------------------------------------------------------------- layout pieces
def text(aprx, lyt, x, y, s, size, style="Regular", color="#1f2328", name=None, right=False):
    t = aprx.createTextElement(lyt, arcpy.Point(x, y), "POINT", s, size, FONT, style, name=name)
    try:
        cim = lyt.getDefinition("V3")
        for e in cim.elements:
            if e.name == t.name:
                e.graphic.symbol.symbol.symbol.symbolLayers[0].color = cim_rgb(color)
        lyt.setDefinition(cim)
    except Exception:
        pass
    t = lyt.listElements("TEXT_ELEMENT", t.name)[0]
    if right:
        t.elementPositionX = x - t.elementWidth
    return t


def hline(aprx, lyt, x1, x2, y, name):
    try:
        line = arcpy.Polyline(arcpy.Array([arcpy.Point(x1, y), arcpy.Point(x2, y)]))
        aprx.createGraphicElement(lyt, line, name=name)
    except Exception as e:
        log("   (rule line skipped: {})".format(e))


def surrounds(aprx, lyt, mf, legend_keep, legend_title):
    # north arrow
    try:
        na_style = aprx.listStyleItems("ArcGIS 2D", "NORTH_ARROW", "ArcGIS North 1")[0]
        na = lyt.createMapSurroundElement(arcpy.Point(398, 98), "NORTH_ARROW", mf, na_style, "North Arrow")
        na.elementHeight = 14
        na.elementPositionX = 400 - na.elementWidth
        na.elementPositionY = 95
    except Exception as e:
        log("   (north arrow skipped: {})".format(e))
    # scale bar in km
    try:
        sb_style = aprx.listStyleItems("ArcGIS 2D", "SCALE_BAR", "Alternating Scale Bar 1")[0]
        sb = lyt.createMapSurroundElement(arcpy.Point(300, 96), "SCALE_BAR", mf, sb_style, "Scale Bar")
        sb.elementWidth = 70
        cim = lyt.getDefinition("V3")
        for e in cim.elements:
            if e.name == "Scale Bar":
                e.units.uwkid = 9036          # kilometres
                e.unitLabel = "km"
                e.divisions = 2
                e.subdivisions = 2
        lyt.setDefinition(cim)
    except Exception as e:
        log("   (scale bar units skipped: {})".format(e))
    # legend
    try:
        leg = lyt.createMapSurroundElement(arcpy.Point(12.6, 40), "LEGEND", mf, None, "Legend")
        for itm in list(leg.items):
            if itm.name not in legend_keep:
                leg.removeItem(itm)
        leg.title = legend_title
        leg.showTitle = True
        leg.elementPositionX = 12.6
        leg.elementPositionY = 78 - leg.elementHeight
    except Exception as e:
        log("   (legend skipped: {})".format(e))


def build_layout(aprx, name, num, title, subtitle, main_map, ext, locator_map, loc_ext,
                 legend_keep, legend_title, findings=None):
    lyt = aprx.createLayout(420, 297, "MILLIMETER", name)
    text(aprx, lyt, 12.6, 276, title, 30, "Bold", name="Title")
    text(aprx, lyt, 12.6, 266, subtitle, 14, "Regular", "#5b6168", name="Subtitle")
    hline(aprx, lyt, 12.6, 407.4, 262, "Rule top")

    mf = lyt.createMapFrame(rect(12.6, 90.6, 407.4, 258.4), main_map, "Main Map")
    mf.camera.setExtent(ext)
    surrounds(aprx, lyt, mf, legend_keep, legend_title)
    hline(aprx, lyt, 12.6, 407.4, 82, "Rule bottom")

    if findings:
        text(aprx, lyt, 145, 75, "KEY FINDINGS", 9, "Bold", "#5b6168", name="FindingsHead")
        text(aprx, lyt, 145, 30, findings, 11, "Regular", name="Findings")

    loc = lyt.createMapFrame(rect(294, 19, 344, 75), locator_map, "Locator")
    loc.camera.setExtent(loc_ext)
    text(aprx, lyt, 300, 77, "LOCATION IN NIGERIA", 8, "Bold", "#5b6168", name="LocHead")

    text(aprx, lyt, 353, 75, "DATA & METHOD", 8, "Bold", "#5b6168", name="NotesHead")
    text(aprx, lyt, 353, 44, NOTES, 7.5, "Regular", name="Notes")
    text(aprx, lyt, 353, 16, "Map: {}  -  {}\nProjection: Africa Albers Equal Area Conic".format(AUTHOR, MAP_DATE),
         7, "Regular", "#5b6168", name="Credits")
    return lyt


def padded(extent, px=0.035, py=0.08):
    dx, dy = (extent.XMax - extent.XMin) * px, (extent.YMax - extent.YMin) * py
    return arcpy.Extent(extent.XMin - dx, extent.YMin - dy, extent.XMax + dx, extent.YMax + dy,
                        spatial_reference=extent.spatialReference)


# ---------------------------------------------------------------- main
def main():
    ver = arcpy.GetInstallInfo()["Version"]
    log("ArcGIS Pro {}".format(ver))
    if int(ver.split(".")[0]) < 3:
        raise RuntimeError("This script needs ArcGIS Pro 3.0 or later (layout creation tools).")

    slope_tif = need("ndvi_slope_per_decade.tif")
    class_tif = need("trend_class.tif")
    mean_tif = need("ndvi_mean_2001_2025.tif")
    state_shp = need("trend_by_state.shp")
    lga_shp = need("trend_by_lga.shp")
    ctx_shp = os.path.join(DATA_DIR, "nigeria_states_context.shp")
    has_ctx = os.path.exists(ctx_shp)
    if not has_ctx:
        log("   nigeria_states_context.shp not found: maps will build without the grey Nigeria backdrop.")

    os.makedirs(EXPORT_DIR, exist_ok=True)
    if not arcpy.Exists(GDB):
        arcpy.management.CreateFileGDB(DATA_DIR, os.path.basename(GDB))

    log("1/5  Copying vectors into the geodatabase ...")
    states = os.path.join(GDB, "trend_by_state")
    lgas = os.path.join(GDB, "trend_by_lga")
    arcpy.management.CopyFeatures(state_shp, states)
    arcpy.management.CopyFeatures(lga_shp, lgas)
    arcpy.management.AddField(lgas, "net_bal", "DOUBLE", field_alias="Net greening balance (pts)")
    arcpy.management.CalculateField(lgas, "net_bal", "!pct_green! - !pct_brown!", "PYTHON3")
    ctx = None
    if has_ctx:
        ctx = os.path.join(GDB, "nigeria_states_context")
        arcpy.management.CopyFeatures(ctx_shp, ctx)

    log("2/5  Clipping rasters to the 10 states (fixes the NoData box) ...")
    rasters = {}
    for key, src, nod in [("slope", slope_tif, "-9999"), ("class", class_tif, "-128"), ("mean", mean_tif, "-9999")]:
        out = os.path.join(GDB, "r_" + key)
        arcpy.management.Clip(src, "#", out, states, nod, "ClippingGeometry", "NO_MAINTAIN_EXTENT")
        arcpy.management.CalculateStatistics(out)
        rasters[key] = out
        log("     {} done".format(key))

    log("3/5  Building maps ...")
    aprx = arcpy.mp.ArcGISProject("CURRENT")
    for lyt in aprx.listLayouts(PREFIX + "*"):
        aprx.deleteItem(lyt)
    for m in aprx.listMaps(PREFIX + "*"):
        aprx.deleteItem(m)

    def new_map(name):
        m = aprx.createMap(name, "MAP")
        m.spatialReference = SR_MAP
        for l in m.listLayers():          # remove any default basemap
            m.removeLayer(l)
        if BASEMAP:
            try:
                m.addBasemap(BASEMAP)
            except Exception as e:
                log("   (basemap skipped: {})".format(e))
        if ctx:
            c = m.addDataFromPath(ctx)
            c.name = "Nigeria (other states)"
            simple_fill(c, "#e4e1d9", "#ffffff", 0.5)
        return m

    def lift_above_backdrop(m, lyr):
        """Rasters can be placed under vector layers; keep them above the grey backdrop."""
        for c in m.listLayers("Nigeria (other states)"):
            try:
                m.moveLayer(c, lyr, "BEFORE")
            except Exception as e:
                log("   (layer reorder skipped: {})".format(e))

    def state_outlines(m, labelled=True):
        s = m.addDataFromPath(states)
        s.name = "State boundaries"
        simple_fill(s, "#ffffff", "#2b2b2b", 1.0, fill_alpha=0)
        if labelled:
            label(s, "Upper($feature.ADM1_NAME)", 9, True)
        return s

    # Map 1-3: rasters
    m1 = new_map(PREFIX + " Map1 NDVI trend")
    r1 = m1.addDataFromPath(rasters["slope"]); lift_above_backdrop(m1, r1); r1.name = "NDVI change per decade"
    classify_raster(r1, SL_BREAKS, SL_COLS, SL_LABS)
    s1 = state_outlines(m1)

    m2 = new_map(PREFIX + " Map2 Trend class")
    r2 = m2.addDataFromPath(rasters["class"]); lift_above_backdrop(m2, r2); r2.name = "Trend class"
    classify_raster(r2, CL_BREAKS, CL_COLS, CL_LABS)
    state_outlines(m2)

    m3 = new_map(PREFIX + " Map3 Mean NDVI")
    r3 = m3.addDataFromPath(rasters["mean"]); lift_above_backdrop(m3, r3); r3.name = "Mean Jul-Oct NDVI 2001-2025"
    classify_raster(r3, MN_BREAKS, MN_COLS, MN_LABS)
    state_outlines(m3)

    # Map 4: states choropleth
    m4 = new_map(PREFIX + " Map4 State scorecard")
    s4 = m4.addDataFromPath(states); s4.name = "Mean NDVI change per decade"
    graduated(s4, "slope_dec", SL_BREAKS, SL_COLS, SL_LABS, outline="#2b2b2b", width=0.8)
    label(s4, "Upper($feature.ADM1_NAME) + TextFormatting.NewLine + "
              "IIf($feature.slope_dec > 0, '+', '') + Text($feature.slope_dec, '0.000') + ' / decade'", 9, True)

    # Map 5: LGA net balance
    m5 = new_map(PREFIX + " Map5 LGA balance")
    l5 = m5.addDataFromPath(lgas); l5.name = "Net greening balance (pts)"
    graduated(l5, "net_bal", NET_BREAKS, SL_COLS, NET_LABS, outline="#ffffff", width=0.25)
    state_outlines(m5)

    # Locator map
    loc = aprx.createMap(PREFIX + " Locator", "MAP")
    loc.spatialReference = SR_MAP
    for l in loc.listLayers():
        loc.removeLayer(l)
    lc = None
    if ctx:
        lc = loc.addDataFromPath(ctx); simple_fill(lc, "#e4e1d9", "#ffffff", 0.3)
    ls = loc.addDataFromPath(states); simple_fill(ls, "#4d7c5a", "#ffffff", 0.3)
    if lc:
        try:
            loc.moveLayer(lc, ls, "BEFORE")
        except Exception:
            pass

    log("4/5  Building layouts ...")
    tmp = aprx.createLayout(420, 297, "MILLIMETER", PREFIX + " temp")
    tmf = tmp.createMapFrame(rect(12.6, 90.6, 407.4, 258.4), m1, "tmp")
    main_ext = padded(tmf.getLayerExtent(s1, False, True))
    tmf2 = tmp.createMapFrame(rect(300, 20, 340, 70), loc, "tmp2")
    loc_ext = padded(tmf2.getLayerExtent(lc if lc else ls, False, True), 0.06, 0.06)
    aprx.deleteItem(tmp)

    lyts = []
    lyts.append(build_layout(
        aprx, PREFIX + " Map1 NDVI trend", 1, "Is the Sahel greening or browning?",
        "Change in growing-season greenness (NDVI) per decade, northern Nigeria, 2001-2025",
        m1, main_ext, loc, loc_ext, [r1.name], "NDVI CHANGE PER DECADE (SEN'S SLOPE)",
        "-  Across the 10 states, greenness rose by an average\n   of +{:.3f} NDVI per decade.\n\n"
        "-  Borno (+0.030), Katsina (+0.030) and Zamfara (+0.029)\n   greened fastest.\n\n"
        "-  Gombe (-0.020), Kebbi (-0.015) and Bauchi (-0.009)\n   are the only states with a net decline.".format(GEE_MEAN_SLOPE)))
    lyts.append(build_layout(
        aprx, PREFIX + " Map2 Trend class", 2, "Where the change is statistically real",
        "Pixels with a significant NDVI trend (Mann-Kendall p < 0.05), 2001-2025",
        m2, main_ext, loc, loc_ext, [r2.name], "TREND CLASS",
        "-  {:.1f}% of the study area greened significantly;\n   {:.1f}% browned significantly.\n\n"
        "-  Katsina has the largest greening share (64.9%),\n   with only 2.9% browning.\n\n"
        "-  Browning clusters in the south: Kebbi (39.6%),\n   Gombe (39.3%) and Bauchi (33.7%).".format(GEE_PCT_GREEN, GEE_PCT_BROWN)))
    lyts.append(build_layout(
        aprx, PREFIX + " Map3 Mean NDVI", 3, "The baseline: how green is the north in the rains?",
        "Long-term mean growing-season NDVI (July-October), 2001-2025",
        m3, main_ext, loc, loc_ext, [r3.name], "MEAN JUL-OCT NDVI, 2001-2025",
        "-  Average July-October NDVI across the study\n   area is {:.2f}.\n\n"
        "-  Greenness falls from the Guinea savanna in the\n   south towards the Sahel edge in the far north.\n\n"
        "-  Read the trend maps against this baseline: a +0.03\n   change matters more where NDVI is low.".format(GEE_MEAN_NDVI)))

    # Map 4 with bar chart picture
    lyt4 = build_layout(
        aprx, PREFIX + " Map4 State scorecard", 4, "State scorecard: who is greening, who is browning?",
        "Mean NDVI change per decade and share of each state with a significant trend, 2001-2025",
        m4, main_ext, loc, loc_ext, [s4.name], "MEAN NDVI CHANGE PER DECADE")
    try:
        rows = sorted(arcpy.da.SearchCursor(states, ["ADM1_NAME", "pct_green", "pct_brown"]), key=lambda r: r[1])
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5.6, 3.6), dpi=250)
        y = range(len(rows))
        ax.barh(list(y), [r[1] for r in rows], color="#1a9641", height=0.62, label="Greening")
        ax.barh(list(y), [-r[2] for r in rows], color="#a6611a", height=0.62, label="Browning")
        ax.set_yticks(list(y)); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
        ax.axvline(0, color="#1f2328", lw=0.8); ax.set_xlim(-50, 75)
        ax.set_xticks([-40, -20, 0, 20, 40, 60]); ax.set_xticklabels(["40%", "20%", "0", "20%", "40%", "60%"], fontsize=7)
        for sp in ["top", "right", "left"]:
            ax.spines[sp].set_visible(False)
        ax.tick_params(length=0); ax.grid(axis="x", color="#eceae4", lw=0.6); ax.set_axisbelow(True)
        ax.legend(loc="lower right", fontsize=7, frameon=False)
        fig.tight_layout()
        chart = os.path.join(EXPORT_DIR, "_state_chart.png")
        fig.savefig(chart, transparent=True); plt.close(fig)
        text(aprx, lyt4, 145, 75, "SHARE OF STATE AREA WITH A SIGNIFICANT TREND", 9, "Bold", "#5b6168", name="ChartHead")
        aprx.createPictureElement(lyt4, rect(145, 12, 285, 72), chart, "State chart")
    except Exception as e:
        log("   (state chart skipped: {}). Add one by hand: Insert > Chart, or Insert > Picture.".format(e))
    lyts.append(lyt4)

    # Map 5 with top-5 lists
    lyt5 = build_layout(
        aprx, PREFIX + " Map5 LGA balance", 5, "Local hotspots: the greening balance by LGA",
        "Net share of each Local Government Area with significant greening minus browning, 2001-2025",
        m5, main_ext, loc, loc_ext, [l5.name], "NET GREENING BALANCE (PERCENTAGE POINTS)")
    rows = list(arcpy.da.SearchCursor(lgas, ["ADM2_NAME", "ADM1_NAME", "net_bal"]))
    top_g = sorted(rows, key=lambda r: -r[2])[:5]
    top_b = sorted(rows, key=lambda r: r[2])[:5]
    text(aprx, lyt5, 145, 75, "MOST GREENING LGAs (net pts)", 9, "Bold", "#1a7a3c", name="TopGHead")
    text(aprx, lyt5, 145, 28, "\n".join("{}. {} ({})   +{:.0f}".format(i + 1, r[0], r[1], r[2]) for i, r in enumerate(top_g)),
         10, "Regular", name="TopG")
    text(aprx, lyt5, 217, 75, "MOST BROWNING LGAs (net pts)", 9, "Bold", "#8c510a", name="TopBHead")
    text(aprx, lyt5, 217, 28, "\n".join("{}. {} ({})   {:.0f}".format(i + 1, r[0], r[1], r[2]) for i, r in enumerate(top_b)),
         10, "Regular", name="TopB")
    text(aprx, lyt5, 145, 14, "Net balance = % of LGA area significantly greening - % significantly browning.",
         8.5, "Regular", "#5b6168", name="NetNote")
    lyts.append(lyt5)

    log("5/5  Exporting PDF + PNG ...")
    for lyt in lyts:
        base = os.path.join(EXPORT_DIR, lyt.name.replace(" ", "_"))
        lyt.exportToPDF(base + ".pdf", resolution=300)
        lyt.exportToPNG(base + ".png", resolution=200)
        log("     " + os.path.basename(base))
    aprx.save()
    log("Tip: for coordinate ticks around each map, select its map frame > Insert > Grid > Black Vertical Label Graticule.")
    log("Done. Open the layouts from the Catalog pane (Layouts) or see {}".format(EXPORT_DIR))


main()
