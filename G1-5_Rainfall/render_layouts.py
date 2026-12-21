"""Render the four G1-5 rainfall maps (A4 landscape, 300 dpi PNG) outside ArcGIS Pro.

Inputs: the GEE_MapGallery_05_Rainfall exports from MapGallery_05_Rainfall.js.
Usage:  python render_layouts.py [DATA_DIR] [OUT_DIR]
"""
import os
import sys
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
from pyproj import Transformer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Rectangle, Polygon as MplPolygon
import matplotlib.patheffects as pe

for f in font_manager.findSystemFonts():
    if "/inter/" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"

DATA = sys.argv[1] if len(sys.argv) > 1 else "GEE_MapGallery_05_Rainfall"
OUT = sys.argv[2] if len(sys.argv) > 2 else "Map_Exports"
os.makedirs(OUT, exist_ok=True)
UTM = "EPSG:32632"
DPI = 150
W_IN, H_IN = 11.693, 8.268          # A4 landscape
INK = "#1F2A33"
GREY = "#5B6770"
BG = "#F4F5F7"

# ---------------- data ----------------
RASTERS = {"clim": "rain_climatology_1991_2020", "tgt": "rain_target_year", "anom": "rain_anomaly_pct"}
states = gpd.read_file(f"{DATA}/rain_by_state.shp").set_crs("EPSG:4326", allow_override=True)
states_u = states.to_crs(UTM)
nigeria_u = states_u.dissolve()


def load_raster(name):
    with rasterio.open(f"{DATA}/{RASTERS[name]}.tif") as src:
        tr, w, h = calculate_default_transform(src.crs, UTM, src.width, src.height, *src.bounds,
                                               resolution=5566)
        dst = np.full((h, w), np.nan, dtype="float32")
        reproject(rasterio.band(src, 1), dst, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=tr, dst_crs=UTM, resampling=Resampling.nearest,
                  src_nodata=np.nan, dst_nodata=np.nan)
    ext = (tr.c, tr.c + tr.a * w, tr.f + tr.e * h, tr.f)
    return dst, ext


# ---------------- map extent ----------------
FIG_W, FIG_H = W_IN * DPI, H_IN * DPI
AX_PX = (88, 266, 1113, 1115)        # left, top, right, bottom in pixels (from reference)
ax_rect = [AX_PX[0] / FIG_W, 1 - AX_PX[3] / FIG_H,
           (AX_PX[2] - AX_PX[0]) / FIG_W, (AX_PX[3] - AX_PX[1]) / FIG_H]
ax_aspect = (ax_rect[2] * W_IN) / (ax_rect[3] * H_IN)
minx, miny, maxx, maxy = nigeria_u.total_bounds
cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
half_h = (maxy - miny) / 2 * 1.075
half_w = half_h * ax_aspect
if half_w < (maxx - minx) / 2 * 1.05:
    half_w = (maxx - minx) / 2 * 1.05
    half_h = half_w / ax_aspect
EXT = (cx - half_w, cx + half_w, cy - half_h, cy + half_h)
inv = Transformer.from_crs(UTM, "EPSG:4326", always_xy=True)


def px(x, y):
    """pixel position (from top-left) -> figure fraction"""
    return x / FIG_W, 1 - y / FIG_H


def edge_ticks(ax):
    x0, x1, y0, y1 = EXT
    xs = np.linspace(x0, x1, 2000)
    ys = np.linspace(y0, y1, 2000)
    kw = dict(fontsize=7.5, color=GREY)
    tick = 6 / DPI * 72  # tick length in points
    for yedge, va, sign in ((y0, "top", -1), (y1, "bottom", 1)):
        lon, _ = inv.transform(xs, np.full_like(xs, yedge))
        for L in range(4, 15, 2):
            if lon.min() < L < lon.max():
                x = np.interp(L, lon, xs)
                ax.annotate("", xy=(x, yedge), xytext=(0, sign * tick), textcoords="offset points",
                            arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6), annotation_clip=False)
                ax.annotate(f"{L}°E", xy=(x, yedge), xytext=(0, sign * (tick + 3)),
                            textcoords="offset points", ha="center", va=va,
                            annotation_clip=False, **kw)
    for xedge, ha, sign in ((x0, "right", -1), (x1, "left", 1)):
        _, lat = inv.transform(np.full_like(ys, xedge), ys)
        for L in range(5, 14, 2):
            if lat.min() < L < lat.max():
                y = np.interp(L, lat, ys)
                ax.annotate("", xy=(xedge, y), xytext=(sign * tick, 0), textcoords="offset points",
                            arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6), annotation_clip=False)
                ax.annotate(f"{L}°N", xy=(xedge, y), xytext=(sign * (tick + 3), 0),
                            textcoords="offset points", ha=ha, va="center",
                            annotation_clip=False, **kw)


def north_arrow(ax):
    x0, x1, y0, y1 = EXT
    w, h = x1 - x0, y1 - y0
    cxa, top, bot = x1 - 0.052 * w, y1 - 0.04 * h, y1 - 0.105 * h
    half = 0.017 * w
    notch = bot + 0.018 * h
    ax.add_patch(MplPolygon([(cxa, top), (cxa - half, bot), (cxa, notch)], closed=True,
                            facecolor=INK, edgecolor=INK, lw=0.8, zorder=10))
    ax.add_patch(MplPolygon([(cxa, top), (cxa + half, bot), (cxa, notch)], closed=True,
                            facecolor="white", edgecolor=INK, lw=0.8, zorder=10))
    ax.text(cxa, top + 0.012 * h, "N", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color=INK, zorder=10)


def scale_bar(ax):
    x0, x1, y0, y1 = EXT
    w, h = x1 - x0, y1 - y0
    sx, sy, bh = x0 + 0.027 * w, y0 + 0.035 * h, 0.011 * h
    for i, col in enumerate([INK, "white", INK]):
        ax.add_patch(Rectangle((sx + i * 100000, sy), 100000, bh, facecolor=col,
                               edgecolor=INK, lw=0.8, zorder=10))
    for i, lab in enumerate(["0", "100", "200", "300"]):
        ax.text(sx + i * 100000, sy + bh + 0.008 * h, lab, ha="center", va="bottom",
                fontsize=7.5, color=INK, zorder=10)
    ax.text(sx + 300000 + 0.01 * w, sy - 0.002 * h, "km", ha="left", va="center",
            fontsize=7.5, color=INK, zorder=10)


def frame(title, subtitle):
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI)
    fig.patch.set_facecolor("white")
    fig.add_artist(Rectangle(px(21, 1219), (1733 - 21) / FIG_W, (1219 - 21) / FIG_H,
                             transform=fig.transFigure, fill=False, edgecolor="#2A3540", lw=1.6))
    fig.text(*px(53, 80), title, fontsize=22, fontweight="bold", color=INK, va="center")
    fig.text(*px(53, 143), subtitle, fontsize=11.5, color=GREY, va="center")
    fig.add_artist(plt.Line2D([53 / FIG_W, 1701 / FIG_W], [1 - 179 / FIG_H] * 2,
                              transform=fig.transFigure, color=INK, lw=0.9))
    ax = fig.add_axes(ax_rect)
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3])
    ax.set_facecolor(BG)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(INK); s.set_linewidth(1.0)
    return fig, ax


def legend(fig, title, labels, colors):
    fig.text(*px(1228, 254), title, fontsize=11, fontweight="bold", color="black", va="center")
    for i, (lab, col) in enumerate(zip(labels, colors)):
        y = 288 + i * 33
        fig.add_artist(Rectangle(px(1228, y + 10), 40 / FIG_W, 20 / FIG_H,
                                 transform=fig.transFigure, facecolor=col,
                                 edgecolor="#8A949C", lw=0.5))
        fig.text(*px(1283, y), lab, fontsize=10.5, color="black", va="center")


def notes(fig, lines, y_start):
    for i, line in enumerate(lines):
        fig.text(*px(1210, y_start + i * 35), line, fontsize=9.5, color=INK, va="center")


def credits(fig):
    lines = ["Data: CHIRPS v2.0 daily rainfall (0.05°), UCSB Climate",
             "Hazards Center, processed in Google Earth Engine.",
             "Boundaries: FAO GAUL 2015 (level 1)."]
    for i, l in enumerate(lines):
        fig.text(*px(1210, 1068 + i * 26.5), l, fontsize=7, color=GREY, va="center")
    fig.text(*px(1210, 1169), "Map: Progress Peter Akpan · April 2026", fontsize=7,
             color=GREY, va="center")
    fig.text(*px(1210, 1187), "Projection: WGS 1984 UTM Zone 32N", fontsize=7,
             color=GREY, va="center")


def outlines(ax, state_lw=0.4, state_col="#3D4850"):
    states_u.boundary.plot(ax=ax, color=state_col, lw=state_lw, zorder=5)
    nigeria_u.boundary.plot(ax=ax, color=INK, lw=1.2, zorder=6)


def finish(fig, ax, name):
    north_arrow(ax); scale_bar(ax); edge_ticks(ax); credits(fig)
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3])
    ax.set_xlabel(""); ax.set_ylabel("")
    fig.savefig(f"{OUT}/{name}.png", dpi=300)
    fig.savefig(f"{OUT}/{name}.pdf")
    plt.close(fig)
    print("saved", name)


# ---------------- classes ----------------
RAIN_B = [-1e9, 500, 750, 1000, 1250, 1500, 2000, 2500, 3000, 1e9]
RAIN_C = ["#F7FBFF", "#DEEBF7", "#C6DBEF", "#9ECAE1", "#6BAED6", "#4292C6", "#2171B5",
          "#08519C", "#08306B"]
RAIN_L = ["Under 500", "500–750", "750–1,000", "1,000–1,250", "1,250–1,500", "1,500–2,000",
          "2,000–2,500", "2,500–3,000", "Over 3,000"]
ANOM_B = [-1e9, -20, -10, -5, 5, 10, 20, 1e9]
ANOM_C = ["#8C510A", "#D8B365", "#F6E8C3", "#F5F5F5", "#C7EAE5", "#5AB4AC", "#01665E"]
ANOM_L = ["Over 20% drier", "10–20% drier", "5–10% drier", "Near normal (±5%)",
          "5–10% wetter", "10–20% wetter", "Over 20% wetter"]


def raster_map(name, rname, title, subtitle, legtitle, bounds, colors, labels, note_lines, note_y):
    arr, ext = load_raster(rname)
    fig, ax = frame(title, subtitle)
    cmap = ListedColormap(colors); cmap.set_bad(alpha=0)
    ax.imshow(np.ma.masked_invalid(arr), extent=ext, cmap=cmap,
              norm=BoundaryNorm(bounds, cmap.N), interpolation="nearest", zorder=2)
    outlines(ax)
    legend(fig, legtitle, labels, colors)
    notes(fig, note_lines, note_y)
    finish(fig, ax, name)


def fmt_pct(v):
    r = int(round(v))
    if r == 0:
        return "+0%"
    return f"+{r}%" if r > 0 else f"−{abs(r)}%"


def state_map():
    fig, ax = frame("2025 Rainfall by State",
                    "Average rainfall anomaly per state, 2025 vs 1991–2020 (%)")
    cls = np.digitize(states_u["anom_pct"], ANOM_B[1:-1], right=True)
    states_u.assign(col=[ANOM_C[c] for c in cls]).plot(
        ax=ax, color=states_u.assign(col=[ANOM_C[c] for c in cls])["col"],
        edgecolor=GREY, lw=0.4, zorder=3)
    nigeria_u.boundary.plot(ax=ax, color=INK, lw=1.2, zorder=6)
    offsets = {"Lagos": (0, 0), "Rivers": (-12000, 8000), "Akwa Ibom": (6000, -10000),
               "Abia": (8000, 6000), "Imo": (-4000, 0), "Anambra": (-8000, 4000),
               "Enugu": (6000, 6000), "Ebonyi": (8000, 0), "Bayelsa": (0, 0)}
    for _, r in states_u.iterrows():
        p = r.geometry.representative_point() if r["ADM1_NAME"] in ("Lagos",) else r.geometry.centroid
        if not r.geometry.contains(p):
            p = r.geometry.representative_point()
        dx, dy = offsets.get(r["ADM1_NAME"], (0, 0))
        ax.text(p.x + dx, p.y + dy, f"{r['ADM1_NAME']}\n{fmt_pct(r['anom_pct'])}", ha="center",
                va="center", fontsize=6.3, color=INK, linespacing=1.05, zorder=8,
                path_effects=[pe.withStroke(linewidth=1.8, foreground="white")])
    legend(fig, "2025 vs 1991–2020", ANOM_L, ANOM_C)
    wet = int((states_u["anom_pct"] >= 10).sum())
    dry = int((states_u["anom_pct"] <= -10).sum())
    print("wet>=10:", wet, "dry<=-10:", dry)
    notes(fig, [f"{wet} northern states were at least 10% wetter than",
                f"normal; {dry} states, mostly in the south and",
                "Middle Belt, were at least 10% drier."], 563)
    finish(fig, ax, "G1-5_Map4_State_Anomaly")


if __name__ == "__main__":
    s = states_u.set_index("ADM1_NAME")
    # National figures (1,233 mm and 1,197 mm) are the Nigeria-wide means printed by the Earth Engine Console.
    raster_map("G1-5_Map1_Rainfall_Climatology", "clim", "Nigeria's Rainfall Gradient",
               "Average annual rainfall, 1991–2020 (mm per year)", "Rainfall (mm/yr)",
               RAIN_B, RAIN_C, RAIN_L,
               ["Rain falls nearly six times as heavily on the",
                "coast as in the far north: Bayelsa averages",
                f"{s.loc['Bayelsa','clim_mm']:,.0f} mm a year, Yobe {s.loc['Yobe','clim_mm']:,.0f} mm. Nigeria's",
                "average is 1,233 mm."], 636)
    raster_map("G1-5_Map2_Rainfall_2025", "tgt", "Rainfall in 2025",
               "Total rainfall, January–December 2025 (mm)", "Rainfall (mm)",
               RAIN_B, RAIN_C, RAIN_L,
               ["Nigeria averaged 1,197 mm of rain in 2025,",
                "against a 1991–2020 normal of 1,233 mm.",
                "Same classes as the normal map, so the two",
                "can be compared side by side."], 636)
    top = s["anom_pct"].sort_values(ascending=False)
    bot = s["anom_pct"].sort_values()
    wet_txt = ", ".join(f"{n} {fmt_pct(v)}" for n, v in top.head(3).items())
    dry_txt = ", ".join(f"{n} {fmt_pct(v)}" for n, v in bot.head(3).items())
    raster_map("G1-5_Map3_Rainfall_Anomaly", "anom", "A Wet North, a Dry South",
               "Rainfall anomaly 2025 · % difference from the 1991–2020 average",
               "2025 vs 1991–2020", ANOM_B, ANOM_C, ANOM_L,
               ["The far north was wetter than normal in 2025:", wet_txt + ".",
                "Much of the south and Middle Belt was drier:", dry_txt + "."], 563)
    state_map()
