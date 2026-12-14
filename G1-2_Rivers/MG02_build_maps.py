# -*- coding: utf-8 -*-
r"""
MG02_build_maps.py  -  GEE Map Gallery G1-2: Rivers and Basins of Nigeria
Author: Progress Peter Akpan

Builds four finished maps + layouts in ArcGIS Pro from the Earth Engine exports:
  1. Rivers of Nigeria
  2. Major River Basins of Nigeria
  3. Sub-Basins of Nigeria
  4. Relief of Nigeria
and exports each layout to PNG (300 dpi) and PDF.

HOW TO RUN (inside ArcGIS Pro)
  1. Put every data file in  C:\GIS\MG02_Rivers\data  (the FILES list below).
  2. Save this script in      C:\GIS\MG02_Rivers
  3. Open (or create) an ArcGIS Pro project.
  4. Analysis tab > Python > Python Window, paste this line and press Enter:
        exec(open(r"C:\GIS\MG02_Rivers\MG02_build_maps.py", encoding="utf-8").read())
  5. Wait 2-5 minutes. Messages appear in the Python window as each step finishes.

If you keep the data somewhere else, change BASE below. Nothing else needs editing.
"""
import os
import arcpy

# ----------------------------------------------------------------- settings
BASE = r"C:\GIS\MG02_Rivers"          # <- change this if your folder is elsewhere
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "exports")
GDB = os.path.join(BASE, "MG02.gdb")

FILES = {
    "rivers": "MG02_rivers.shp",
    "l3": "MG02_basins_l3.shp",
    "l5": "MG02_basins_l5.shp",
    "dem": "MG02_dem_90m.tif",
    "hs": "MG02_hillshade_90m.tif",
    "nigeria": "MG02_nigeria_boundary.shp",
    "neighbours": "MG02_neighbours.shp",
}

# Map extent (degrees) and page layout (inches) - same as the preview images
EXT = (2.3, 3.9, 15.0, 14.3)               # xmin, ymin, xmax, ymax
PAGE_W, PAGE_H = 14.0, 9.6
MF_X, MF_Y, MF_H = 0.63, 0.48, 7.58
MF_W = MF_H * (EXT[2] - EXT[0]) / (EXT[3] - EXT[1])
PANEL_X = MF_X + MF_W + 0.4
FONT = "Segoe UI"

CREDIT = ("Projection: GCS WGS 1984 (EPSG:4326)\n"
          "Data: WWF HydroSHEDS (Free-Flowing Rivers, HydroBASINS);\n"
          "Copernicus DEM GLO-30; FAO GAUL 2015. Processed in Google Earth Engine.\n"
          "Map: Progress Peter Akpan | GEE Map Gallery G1-2 | Dec 2026")

# Colours (hex)
BLUES = ["08306b", "2171b5", "6baed6", "b9d6ea"]
BASIN_COLOURS = {
    "Niger Basin": "c9b6d9",
    "Lake Chad Basin": "a9cfd8",
    "South-West Coastal Basins": "f1b6a8",
    "South-East Coastal Basins": "b8d4a8",
    "Cross River Basin": "e7c89a",
}
# a point inside each major basin, used to name the 5 HydroBASINS L3 polygons
BASIN_REF = {
    "Niger Basin": (8.0, 10.5),
    "Lake Chad Basin": (11.6, 12.3),
    "South-West Coastal Basins": (4.2, 7.1),
    "South-East Coastal Basins": (6.9, 5.1),
    "Cross River Basin": (8.4, 6.0),
}
PASTELS = ["f2e2c4", "dbe8cf", "e6dcef", "f6d9cf", "d5e8ec", "efe8c4", "e3d3c3", "d9e2f0"]
HYPSO = ["5f9e6e", "8fbf7a", "c8dc8f", "efe3a1", "e7c27f", "cf9a62", "a8714a", "8b6f5c", "cfc6bd", "ffffff"]

# River name labels placed on the layout: (name, lon, lat, rotation)
RIVER_LABELS = {
    "Niger": (4.25, 10.55, 72), "Benue": (8.75, 8.2, 8), "Sokoto-Rima": (5.2, 13.3, 0),
    "Gongola": (11.35, 10.55, 80), "Komadugu-Yobe": (12.4, 13.35, -3),
    "Cross River": (9.25, 6.05, -15), "Ogun": (3.15, 7.75, 88),
}

warnings = []


def say(msg):
    print(msg)
    try:
        arcpy.AddMessage(msg)
    except Exception:
        pass


def warn(step, err):
    m = "  ! Skipped: {} ({})".format(step, err)
    warnings.append(m)
    say(m)


def rgb(h, a=100):
    h = h.lstrip("#")
    return {"RGB": [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a]}


def page_xy(lon, lat):
    x = MF_X + (lon - EXT[0]) / (EXT[2] - EXT[0]) * MF_W
    y = MF_Y + (lat - EXT[1]) / (EXT[3] - EXT[1]) * MF_H
    return x, y


# ----------------------------------------------------------------- 0. checks
say("MG02 build: checking files ...")
missing = [f for f in FILES.values() if not os.path.exists(os.path.join(DATA, f))]
if missing:
    raise SystemExit("Missing files in {}:\n  {}\nDownload them from Google Drive "
                     "(GEE_MapGallery_02_Rivers) and run again.".format(DATA, "\n  ".join(missing)))
P = {k: os.path.join(DATA, v) for k, v in FILES.items()}
os.makedirs(OUT, exist_ok=True)
arcpy.env.overwriteOutput = True
aprx = arcpy.mp.ArcGISProject("CURRENT")
if not arcpy.Exists(GDB):
    arcpy.management.CreateFileGDB(BASE, "MG02.gdb")
WGS84 = arcpy.SpatialReference(4326)

# ----------------------------------------------------------------- 1. prepare data
say("Step 1/4: clipping basins and rasters to Nigeria (2-4 minutes) ...")
l3_ng = os.path.join(GDB, "basins_l3_ng")
l5_ng = os.path.join(GDB, "basins_l5_ng")
dem_ng = os.path.join(GDB, "dem_ng")
hs_ng = os.path.join(GDB, "hillshade_ng")

arcpy.analysis.Clip(P["l3"], P["nigeria"], l3_ng)
arcpy.analysis.Clip(P["l5"], P["nigeria"], l5_ng)

# name the five major basins from their position
if "BASIN_NAME" not in [f.name for f in arcpy.ListFields(l3_ng)]:
    arcpy.management.AddField(l3_ng, "BASIN_NAME", "TEXT", field_length=60)
with arcpy.da.UpdateCursor(l3_ng, ["SHAPE@", "BASIN_NAME"]) as cur:
    for shp, _ in cur:
        pt = shp.labelPoint
        name = min(BASIN_REF, key=lambda k: (BASIN_REF[k][0] - pt.X) ** 2 + (BASIN_REF[k][1] - pt.Y) ** 2)
        cur.updateRow([shp, name])

arcpy.management.Clip(P["dem"], "#", dem_ng, P["nigeria"], "-9999", "ClippingGeometry", "NO_MAINTAIN_EXTENT")
arcpy.management.Clip(P["hs"], "#", hs_ng, P["nigeria"], "0", "ClippingGeometry", "NO_MAINTAIN_EXTENT")
say("  done.")


# ----------------------------------------------------------------- symbology helpers
def add(m, path, name):
    lyr = m.addDataFromPath(path)
    lyr.name = name
    return lyr


def style_poly(lyr, fill, outline, width, fill_alpha=100):
    try:
        sym = lyr.symbology
        sym.updateRenderer("SimpleRenderer")
        s = sym.renderer.symbol
        s.color = rgb(fill, fill_alpha) if fill else {"RGB": [0, 0, 0, 0]}
        s.outlineColor = rgb(outline)
        s.outlineWidth = width
        lyr.symbology = sym
    except Exception as e:
        warn("polygon style for " + lyr.name, e)


def style_rivers(lyr, max_order):
    """Graduated colours on RIV_ORD; LOWER order = BIGGER river = thicker + darker."""
    classes = [(4, "Order 3-4 - major rivers", BLUES[0], 3.0),
               (6, "Order 5-6 - large rivers", BLUES[1], 2.0),
               (8, "Order 7-8 - medium rivers", BLUES[2], 1.1),
               (10, "Order 9-10 - minor rivers", BLUES[3], 0.6)]
    classes = [c for c in classes if c[0] <= max_order]
    try:
        lyr.definitionQuery = "RIV_ORD <= {}".format(max_order)
        sym = lyr.symbology
        sym.updateRenderer("GraduatedColorsRenderer")
        r = sym.renderer
        r.classificationField = "RIV_ORD"
        r.classificationMethod = "ManualInterval"
        r.breakCount = len(classes)
        for brk, (up, lab, col, w) in zip(r.classBreaks, classes):
            brk.upperBound = up
            brk.label = lab
            brk.symbol.color = rgb(col)
            brk.symbol.size = w
        lyr.symbology = sym
    except Exception as e:
        warn("river classes", e)


def style_basins_l3(lyr, filled=True):
    try:
        sym = lyr.symbology
        sym.updateRenderer("UniqueValueRenderer")
        sym.renderer.fields = ["BASIN_NAME"]
        for grp in sym.renderer.groups:
            for itm in grp.items:
                name = itm.values[0][0]
                itm.symbol.color = rgb(BASIN_COLOURS.get(name, "dddddd"), 100 if filled else 0)
                itm.symbol.outlineColor = rgb("4a3828")
                itm.symbol.outlineWidth = 2.0
                itm.label = name
        lyr.symbology = sym
    except Exception as e:
        warn("major basin colours", e)


def style_basins_l5(lyr):
    try:
        sym = lyr.symbology
        sym.updateRenderer("UniqueValueRenderer")
        sym.renderer.fields = ["HYBAS_ID"]
        i = 0
        for grp in sym.renderer.groups:
            for itm in grp.items:
                itm.symbol.color = rgb(PASTELS[i % len(PASTELS)])
                itm.symbol.outlineColor = rgb("8a6a4c")
                itm.symbol.outlineWidth = 0.6
                i += 1
        lyr.symbology = sym
    except Exception as e:
        warn("sub-basin tints", e)


def style_hillshade(lyr):
    try:
        sym = lyr.symbology
        sym.updateColorizer("RasterStretchColorizer")
        sym.colorizer.stretchType = "MinimumMaximum"
        ramps = aprx.listColorRamps("Black to White")
        if ramps:
            sym.colorizer.colorRamp = ramps[0]
        lyr.symbology = sym
    except Exception as e:
        warn("hillshade grey ramp", e)


def style_dem(lyr):
    try:
        sym = lyr.symbology
        sym.updateColorizer("RasterStretchColorizer")
        sym.colorizer.stretchType = "MinimumMaximum"
        for name in ("Elevation #1", "Elevation #2", "Elevation #4"):
            ramps = aprx.listColorRamps(name)
            if ramps:
                sym.colorizer.colorRamp = ramps[0]
                break
        lyr.symbology = sym
    except Exception as e:
        warn("elevation ramp", e)
    # try the custom green-to-brown ramp used in the preview (falls back silently)
    try:
        cim = lyr.getDefinition("V3")
        ramp = arcpy.cim.CreateCIMObjectFromClassName("CIMMultipartColorRamp", "V3")
        parts = []
        for a, b in zip(HYPSO[:-1], HYPSO[1:]):
            p = arcpy.cim.CreateCIMObjectFromClassName("CIMLinearContinuousColorRamp", "V3")
            c1 = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3")
            c2 = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3")
            c1.values = rgb(a)["RGB"]
            c2.values = rgb(b)["RGB"]
            p.fromColor, p.toColor = c1, c2
            parts.append(p)
        ramp.colorRamps = parts
        ramp.weights = [1.0 / len(parts)] * len(parts)
        cim.colorizer.colorRamp = ramp
        lyr.setDefinition(cim)
    except Exception as e:
        warn("custom hypsometric ramp (Esri 'Elevation' ramp kept)", e)


def ocean_background(m):
    try:
        cim = m.getDefinition("V3")
        c = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3")
        c.values = [214, 228, 236, 100]
        cim.backgroundColor = c
        m.setDefinition(cim)
    except Exception as e:
        warn("ocean background colour", e)


def base_map(name):
    for old in aprx.listMaps(name):
        aprx.deleteItem(old)
    m = aprx.createMap(name, "MAP")
    try:
        m.spatialReference = WGS84
    except Exception as e:
        warn("map coordinate system", e)
    ocean_background(m)
    nb = add(m, P["neighbours"], "Neighbouring countries")
    style_poly(nb, "ece9e2", "b5afa3", 0.6)
    return m


def finish_order(m, top_name):
    """Keep the Nigeria boundary on top of everything."""
    try:
        lyrs = {l.name: l for l in m.listLayers()}
        first = m.listLayers()[0]
        if first.name != top_name:
            m.moveLayer(first, lyrs[top_name], "BEFORE")
    except Exception as e:
        warn("layer order", e)


def add_boundary(m):
    b = add(m, P["nigeria"], "Nigeria national boundary")
    style_poly(b, None, "3a3a3a", 1.6)
    return b


# ----------------------------------------------------------------- 2. maps
say("Step 2/4: building the four maps ...")

# Map 1 - Rivers
m1 = base_map("MG02 Map 1 - Rivers")
hs1 = add(m1, hs_ng, "Relief (hillshade)")
style_hillshade(hs1)
try:
    hs1.transparency = 55
except Exception as e:
    warn("hillshade transparency", e)
rv1 = add(m1, P["rivers"], "Rivers (by stream order)")
style_rivers(rv1, 10)
add_boundary(m1)
finish_order(m1, "Nigeria national boundary")

# Map 2 - Major basins
m2 = base_map("MG02 Map 2 - Major Basins")
hs2 = add(m2, hs_ng, "Relief (hillshade)")
style_hillshade(hs2)
b3 = add(m2, l3_ng, "Major river basins (HydroBASINS L3)")
style_basins_l3(b3)
try:
    b3.transparency = 25
    b3.showLabels = True
    lc = b3.listLabelClasses()[0]
    lc.expression = "Upper($feature.BASIN_NAME)"
except Exception as e:
    warn("basin labels", e)
rv2 = add(m2, P["rivers"], "Rivers (by stream order)")
style_rivers(rv2, 6)
add_boundary(m2)
finish_order(m2, "Nigeria national boundary")

# Map 3 - Sub-basins
m3 = base_map("MG02 Map 3 - Sub-Basins")
hs3 = add(m3, hs_ng, "Relief (hillshade)")
style_hillshade(hs3)
b5 = add(m3, l5_ng, "Sub-basins (HydroBASINS L5)")
style_basins_l5(b5)
try:
    b5.transparency = 25
except Exception as e:
    warn("sub-basin transparency", e)
b3o = add(m3, l3_ng, "Major basin boundary (HydroBASINS L3)")
style_poly(b3o, None, "4a3828", 2.2)
rv3 = add(m3, P["rivers"], "Rivers (by stream order)")
style_rivers(rv3, 8)
add_boundary(m3)
finish_order(m3, "Nigeria national boundary")

# Map 4 - Relief
m4 = base_map("MG02 Map 4 - Relief")
hs4 = add(m4, hs_ng, "Relief (hillshade)")
style_hillshade(hs4)
dm4 = add(m4, dem_ng, "Elevation (m)")
style_dem(dm4)
try:
    dm4.transparency = 35
except Exception as e:
    warn("elevation transparency", e)
rv4 = add(m4, P["rivers"], "Rivers (by stream order)")
style_rivers(rv4, 6)
add_boundary(m4)
finish_order(m4, "Nigeria national boundary")
say("  done.")


# ----------------------------------------------------------------- 3. layouts
say("Step 3/4: building layouts ...")


def text(lyt, x, y, s, size, style="Regular", rot=None, name=None):
    try:
        e = aprx.createTextElement(lyt, arcpy.Point(x, y), "POINT", s, size, FONT, style, name=name)
        if rot:
            try:
                e.elementRotation = rot   # positive = clockwise
            except Exception:
                pass
        return e
    except Exception as err:
        warn("text '{}'".format(s[:20]), err)


def style_item(cls, wildcard, prefer=None):
    items = aprx.listStyleItems("ArcGIS 2D", cls, wildcard)
    if prefer:
        for it in items:
            if prefer in it.name:
                return it
    return items[0] if items else None


def build_layout(name, m, title, subtitle, rivers, hide_in_legend, extra):
    for old in aprx.listLayouts(name):
        aprx.deleteItem(old)
    lyt = aprx.createLayout(PAGE_W, PAGE_H, "INCH", name)
    mf = lyt.createMapFrame(arcpy.Extent(MF_X, MF_Y, MF_X + MF_W, MF_Y + MF_H), m, "Map Frame")
    mf.camera.setExtent(arcpy.Extent(*EXT, spatial_reference=WGS84))

    text(lyt, 0.42, 9.0, title, 30, "Bold", name="Title")
    text(lyt, 0.42, 8.55, subtitle, 13, name="Subtitle")

    for rname in rivers:
        lon, lat, rot = RIVER_LABELS[rname]
        x, y = page_xy(lon, lat)
        text(lyt, x - len(rname) * 0.045, y, rname, 10, "Italic", rot=rot)
    for (s, lon, lat, size, style) in extra:
        x, y = page_xy(lon, lat)
        text(lyt, x - len(s) * 0.04, y, s, size, style)

    try:
        lg = lyt.createMapSurroundElement(arcpy.Point(PANEL_X, 8.1), "LEGEND", mf, name="Legend")
        lg.title = "Legend"
        for itm in list(lg.items):
            if itm.name in hide_in_legend:
                lg.removeItem(itm)
    except Exception as e:
        warn("legend", e)
    try:
        na = style_item("NORTH_ARROW", "ArcGIS North 1")
        lyt.createMapSurroundElement(arcpy.Point(PANEL_X + 2.6, 2.4), "NORTH_ARROW", mf, na, "North Arrow")
    except Exception as e:
        warn("north arrow", e)
    try:
        sb = style_item("SCALE_BAR", "Alternating Scale Bar 1*", "Metric")
        lyt.createMapSurroundElement(arcpy.Point(PANEL_X, 1.55), "SCALE_BAR", mf, sb, "Scale Bar")
    except Exception as e:
        warn("scale bar", e)
    text(lyt, PANEL_X, 0.55, CREDIT, 7.5, name="Credits")
    return lyt


common_hide = ["Relief (hillshade)"]
layouts = [
    build_layout("MG02_Map1_Rivers", m1, "Rivers of Nigeria",
                 "River network by stream order (WWF HydroSHEDS Free-Flowing Rivers) over shaded relief",
                 ["Niger", "Benue", "Sokoto-Rima", "Gongola", "Komadugu-Yobe", "Cross River", "Ogun"],
                 common_hide, [("Lokoja", 6.55, 7.55, 8, "Regular"), ("Niger Delta", 6.0, 4.75, 9, "Italic"),
                               ("Gulf of Guinea", 4.3, 4.9, 11, "Italic")]),
    build_layout("MG02_Map2_MajorBasins", m2, "Major River Basins of Nigeria",
                 "The five HydroBASINS level 3 basins that drain Nigeria, with the main river channels",
                 ["Niger", "Benue"], common_hide, [("Gulf of Guinea", 4.3, 4.9, 11, "Italic")]),
    build_layout("MG02_Map3_SubBasins", m3, "Sub-Basins of Nigeria",
                 "58 HydroBASINS level 5 sub-basins nested in the five major basins, with rivers and relief",
                 ["Niger", "Benue", "Sokoto-Rima", "Gongola", "Komadugu-Yobe"], common_hide,
                 [("Gulf of Guinea", 4.3, 4.9, 11, "Italic")]),
    build_layout("MG02_Map4_Relief", m4, "Relief of Nigeria",
                 "Elevation from the Copernicus 30 m DEM (resampled to 90 m) over hillshade, with the largest rivers",
                 ["Niger", "Benue"], common_hide,
                 [("JOS PLATEAU", 9.0, 9.95, 9, "Bold"), ("MAMBILLA PLATEAU", 11.4, 6.55, 8, "Bold"),
                  ("Niger Delta", 6.0, 4.75, 9, "Italic"), ("Gulf of Guinea", 4.3, 4.9, 11, "Italic")]),
]
say("  done.")

# ----------------------------------------------------------------- 4. export
say("Step 4/4: exporting PNG (300 dpi) and PDF to {} ...".format(OUT))
for lyt in layouts:
    try:
        lyt.exportToPNG(os.path.join(OUT, lyt.name + ".png"), resolution=300)
        lyt.exportToPDF(os.path.join(OUT, lyt.name + ".pdf"), resolution=300)
        say("  exported " + lyt.name)
    except Exception as e:
        warn("export " + lyt.name, e)

aprx.save()
say("\nFinished. Open the Catalog pane > Layouts to see the four layouts.")
if warnings:
    say("{} step(s) were skipped - fix them by hand (see the guide, Manual route):".format(len(warnings)))
    for w in warnings:
        say(w)
