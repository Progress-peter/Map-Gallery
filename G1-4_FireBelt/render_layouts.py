"""render_layouts.py - Map Gallery G1-4, The Fire Belt of Nigeria.

Draws the four A4-landscape layouts (the same design the ArcPy builder makes in ArcGIS Pro)
straight from the Earth Engine exports, without ArcGIS Pro.

Usage:  python render_layouts.py <folder with the GEE exports> <output folder>
Needs:  numpy, pandas, geopandas, rasterio, matplotlib
"""
import os
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch, Rectangle, Polygon as MplPoly
from matplotlib.lines import Line2D

D = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "GEE_MapGallery_04_FireBelt", "")
OUT = os.path.join(sys.argv[2] if len(sys.argv) > 2 else "previews", "")
os.makedirs(OUT, exist_ok=True)
AUTHOR = "Progress Peter Akpan"
DATE = "April 2026"
ASPECT = 1 / np.cos(np.deg2rad(9.0))
KM_PER_DEG = 111.32 * np.cos(np.deg2rad(9.0))

states = gpd.read_file(D + "burned_by_state.shp")
nigeria = states.dissolve()
byyear = pd.read_csv(D + "burned_by_year.csv")

INK = "#1f2a33"
MUTED = "#5b6770"
LAND = "#e9e7e2"


def read(name):
    r = rasterio.open(D + name + ".tif")
    a = r.read(1).astype("float32")
    b = r.bounds
    return a, [b.left, b.right, b.bottom, b.top]


def page(title, subtitle):
    fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
    fig.patch.set_facecolor("white")
    # outer neatline
    fig.add_artist(Rectangle((0.012, 0.017), 0.976, 0.966, transform=fig.transFigure,
                             fill=False, lw=1.2, ec=INK))
    fig.text(0.03, 0.935, title, fontsize=22, fontweight="bold", color=INK, va="center")
    fig.text(0.03, 0.885, subtitle, fontsize=11.5, color=MUTED, va="center")
    fig.add_artist(Line2D([0.03, 0.97], [0.855, 0.855], transform=fig.transFigure, color=INK, lw=0.8))
    ax = fig.add_axes([0.05, 0.075, 0.585, 0.735])
    ax.set_facecolor("#f4f6f7")
    ax.set_xlim(2.4, 15.0)
    ax.set_ylim(3.9, 14.2)
    ax.set_aspect(ASPECT)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_edgecolor(INK)
        s.set_linewidth(0.9)
    return fig, ax


def graticule(ax):
    ax.set_xlim(2.4, 15.0)
    ax.set_ylim(3.9, 14.2)
    xs, ys = list(range(4, 15, 2)), list(range(5, 14, 2))
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{v}°E" for v in xs])
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{v}°N" for v in ys])
    ax.tick_params(axis="both", which="both", direction="out", length=3.5, width=0.7, color=INK,
                   labelsize=7.5, labelcolor=MUTED, top=True, bottom=True, left=True, right=True,
                   labeltop=True, labelbottom=True, labelleft=True, labelright=True, pad=2)


def furniture(fig, ax, source):
    graticule(ax)
    ax.set_xlabel("")
    ax.set_ylabel("")
    # north arrow
    x, y = 14.35, 13.25
    ax.add_patch(MplPoly([[x, y + 0.55], [x - 0.22, y - 0.15], [x, y + 0.05]], closed=True, fc=INK, ec=INK, lw=0.6))
    ax.add_patch(MplPoly([[x, y + 0.55], [x + 0.22, y - 0.15], [x, y + 0.05]], closed=True, fc="white", ec=INK, lw=0.6))
    ax.text(x, y + 0.68, "N", ha="center", va="bottom", fontsize=11, fontweight="bold", color=INK)
    # scale bar 0-300 km
    x0, y0 = 2.75, 4.25
    seg = 100 / KM_PER_DEG
    for i in range(3):
        ax.add_patch(Rectangle((x0 + i * seg, y0), seg, 0.09, fc=INK if i % 2 == 0 else "white", ec=INK, lw=0.6))
    for i in range(4):
        ax.text(x0 + i * seg, y0 + 0.16, f"{i*100}", ha="center", fontsize=7.5, color=INK)
    ax.text(x0 + 3 * seg + 0.12, y0 + 0.03, "km", fontsize=7.5, color=INK, va="center")
    fig.text(0.69, 0.085, source, fontsize=7.2, color=MUTED, va="bottom", linespacing=1.45, wrap=True)
    fig.text(0.69, 0.035, f"Map: {AUTHOR} · {DATE}\nProjection: WGS 1984 UTM Zone 32N",
             fontsize=7.2, color=MUTED, va="bottom")


def legend_block(fig, items, title, y_top=0.82, ncol=1):
    lax = fig.add_axes([0.69, 0.30, 0.28, y_top - 0.30])
    lax.axis("off")
    handles = [Patch(fc=c, ec="#8a8a8a", lw=0.4, label=l) for c, l in items]
    leg = lax.legend(handles=handles, title=title, loc="upper left", frameon=False, fontsize=9.5,
                     title_fontsize=10.5, ncol=ncol, handlelength=2.0, handleheight=1.1, labelspacing=0.45,
                     alignment="left")
    leg.get_title().set_fontweight("bold")
    return lax


def note(fig, text, y):
    fig.text(0.69, y, text, fontsize=9.2, color=INK, va="top", linespacing=1.5)


def raster_map(fig, ax, arr, ext, colors, bounds, zero_transparent=True):
    a = arr.copy()
    if zero_transparent:
        a[a == 0] = np.nan
    cmap = ListedColormap(colors)
    norm = BoundaryNorm(bounds, len(colors))
    nigeria.plot(ax=ax, color=LAND, edgecolor="none", zorder=1)
    ax.imshow(np.ma.masked_invalid(a), extent=ext, cmap=cmap, norm=norm, interpolation="nearest", zorder=2)
    states.boundary.plot(ax=ax, color="#ffffff", lw=0.45, zorder=3)
    states.boundary.plot(ax=ax, color="#3d4850", lw=0.25, zorder=3)
    nigeria.boundary.plot(ax=ax, color=INK, lw=0.9, zorder=4)


def label_states(ax, gdf, fmt, fs=6.2):
    for _, r in gdf.iterrows():
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, fmt(r), ha="center", va="center", fontsize=fs, color=INK, zorder=6,
                path_effects=[matplotlib.patheffects.withStroke(linewidth=1.6, foreground="white")])


import matplotlib.patheffects  # noqa: E402


def save(fig, name):
    """300 dpi PNG + vector PDF."""
    fig.savefig(OUT + name + ".png", dpi=300)
    fig.savefig(OUT + name + ".pdf")

MODIS_SRC = ("Data: MODIS MCD64A1 v6.1 burned area (500 m),\nNASA LP DAAC, processed in Google Earth Engine.\n"
             "Boundaries: FAO GAUL 2015 (level 1).")

# ---------------- G1-4 Map 1: burn frequency ----------------
freq, ext = read("burn_frequency")
fig, ax = page("The Fire Belt of Nigeria", "How often the land burned, 2001–2025 · number of years with a burn detected")
cols = ["#ffffb2", "#fed976", "#feb24c", "#fd8d3c", "#e31a1c", "#800026"]
raster_map(fig, ax, freq, ext, cols, [0.5, 2.5, 5.5, 9.5, 14.5, 19.5, 25.5])
legend_block(fig, [(LAND, "No burn detected")] + list(zip(cols, ["1–2 years", "3–5 years", "6–9 years", "10–14 years", "15–19 years", "20–25 years"])),
             "Years burned (of 25)")
note(fig, "Nigeria averaged 78,728 km² of burned land per year.\nThe belt runs across the Guinea and Sudan\nsavanna, from Kwara and Niger to Borno and\nTaraba. Densely farmed Kano, Katsina and Jigawa,\nand the coastal south, burn least.", 0.58)
furniture(fig, ax, MODIS_SRC)
save(fig, "MG04_Map1_BurnFrequency")
plt.close(fig)

# ---------------- G1-4 Map 2: peak burn month ----------------
pm, ext = read("peak_burn_month")
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
mcols = ["#a50026", "#7b3294", "#c2a5cf", "#d9d0c1", "#c3ccd1", "#a9c3d6", "#8db5d3", "#6fa3cb", "#4f86b8",
         "#ffe08a", "#fdae61", "#f46d43"]
fig, ax = page("When Nigeria Burns", "Peak burn month, 2001–2025 · the calendar month with the most burn detections")
raster_map(fig, ax, pm, ext, mcols, np.arange(0.5, 13.5, 1))
share = [50.7, 13.6, 2.6, 0.4, 0.2, 0.1, 0.1, 0.0, 0.5, 5.8, 8.6, 17.3]
order = [9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7, 8]
legend_block(fig, [(mcols[i], (f"{months[i]}  ({share[i]:.1f}% of burned area)" if share[i] >= 0.1 else f"{months[i]}  (<0.1% of burned area)")) for i in order] + [(LAND, "No burn detected")],
             "Peak month")
note(fig, "January is the peak month on 50.7% of burned\nland; December–February together cover 81.6%.\nBurning follows the harmattan dry season.\nThe far northeast peaks earliest, in\nOctober–November.", 0.40)
furniture(fig, ax, MODIS_SRC)
save(fig, "MG04_Map2_PeakBurnMonth")
plt.close(fig)

# ---------------- G1-4 Map 3: % of state burned per year ----------------
fig, ax = page("Which States Burn Most", "Average share of each state burned per year, 2001–2025 (%)")
bcols = ["#fff5eb", "#fdd0a2", "#fd8d3c", "#d94801", "#7f2704"]
bb = [0, 1, 5, 10, 15, 20]
states["cls"] = pd.cut(states.pct_yr, bb, labels=False, include_lowest=True)
states.plot(ax=ax, color=[bcols[int(c)] for c in states.cls], edgecolor="#5b6770", lw=0.4, zorder=2)
nigeria.boundary.plot(ax=ax, color=INK, lw=0.9, zorder=4)
label_states(ax, states, lambda r: f"{r.ADM1_NAME}\n{r.pct_yr:.1f}%")
legend_block(fig, list(zip(bcols, ["Under 1%", "1–5%", "5–10%", "10–15%", "15–20%"])), "Share burned per year")
note(fig, "Niger burns the most: 19.1% of its area each\nyear (13,552 km²). Benue (16.0%), Borno (13.7%)\nand Enugu (13.6%) follow. Coastal states such\nas Bayelsa, Akwa Ibom and Lagos burn under 1%.", 0.62)
furniture(fig, ax, MODIS_SRC)
save(fig, "MG04_Map3_StatePercentBurned")
plt.close(fig)

# ---------------- G1-4 Map 4: national trend chart layout ----------------
fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
fig.add_artist(Rectangle((0.012, 0.017), 0.976, 0.966, transform=fig.transFigure, fill=False, lw=1.2, ec=INK))
fig.text(0.03, 0.935, "Is Nigeria Burning Less?", fontsize=22, fontweight="bold", color=INK, va="center")
fig.text(0.03, 0.885, "Burned area per year, 2001–2025 (km²) · and the ten states with the most burned land per year",
         fontsize=11.5, color=MUTED, va="center")
fig.add_artist(Line2D([0.03, 0.97], [0.855, 0.855], transform=fig.transFigure, color=INK, lw=0.8))
cax = fig.add_axes([0.07, 0.17, 0.52, 0.62])
bc = ["#b30000" if v == byyear.burned_km2.max() else "#e8743b" for v in byyear.burned_km2]
cax.bar(byyear.year, byyear.burned_km2 / 1000, color=bc, width=0.75)
mean = byyear.burned_km2.mean() / 1000
cax.axhline(mean, color=INK, lw=0.9, ls=(0, (4, 3)))
cax.text(2012.5, mean + 1.5, f"25-yr average: {mean*1000:,.0f} km²", fontsize=8.5, color=INK, ha="center", va="bottom")
cax.set_ylabel("Burned area (thousand km²)", fontsize=10, color=INK)
cax.spines[["top", "right"]].set_visible(False)
cax.tick_params(labelsize=8.5, colors=INK)
cax.set_xticks(range(2001, 2026, 2))
cax.set_ylim(0, 140)
cax.grid(axis="y", color="#e3e6e8", lw=0.6)
cax.set_axisbelow(True)
cax.annotate("2005 peak\n131,526 km²", (2005, 131.5), xytext=(2008.3, 128), fontsize=8.5, color=INK,
             arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
cax.annotate("2025\n61,603 km²", (2025, 61.6), xytext=(2025, 100), fontsize=8.5, color=INK, ha="center",
             arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
sax = fig.add_axes([0.70, 0.17, 0.26, 0.62])
top = states.sort_values("mean_km2", ascending=True).tail(10)
sax.barh(top.ADM1_NAME, top.mean_km2 / 1000, color="#d94801", height=0.65)
for i, v in enumerate(top.mean_km2):
    sax.text(v / 1000 + 0.2, i, f"{v:,.0f}", va="center", fontsize=8, color=INK)
sax.set_xlabel("Average burned area per year (thousand km²)", fontsize=9, color=INK)
sax.spines[["top", "right"]].set_visible(False)
sax.tick_params(labelsize=8.5, colors=INK)
sax.set_xlim(0, 16)
fig.text(0.03, 0.075, "Burned area fell from an average of 105,283 km² a year in 2001–2007 to 67,295 km² a year in 2009–2025.",
         fontsize=10, color=INK)
fig.text(0.03, 0.035, MODIS_SRC.replace("\n", " ") + f"   Chart: {AUTHOR} · {DATE}", fontsize=7.2, color=MUTED)
save(fig, "MG04_Map4_BurnedAreaTrend")
plt.close(fig)

print("done")
