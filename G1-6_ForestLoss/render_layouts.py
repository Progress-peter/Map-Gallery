"""G1-6 Where Nigeria's Forests Fell: five gallery layouts."""
"""
Run: python render_layouts.py [output_folder]
Set DATA_DIR to the unzipped Google Drive export folder (GEE_MapGallery_0X_*).
Needs: numpy pandas geopandas rasterio matplotlib pyproj; Inter font optional.
"""
# ---- shared page layout (same template as G1-4/G1-5) ----
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Polygon as MplPoly
from pyproj import Transformer
import matplotlib.patheffects as pe
HALO = [pe.withStroke(linewidth=2.2, foreground="white")]

for f in fm.findSystemFonts():
    if "/inter/" in f.lower():
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"

INK = "#1f2a33"
GREY = "#5a6570"
LIGHT = "#8a949c"
MAPBG = "#f2f5f7"
LAND = "#e6e6e3"

UTM = "EPSG:32632"
to_utm = Transformer.from_crs("EPSG:4326", UTM, always_xy=True)
to_ll = Transformer.from_crs(UTM, "EPSG:4326", always_xy=True)


def page(title, subtitle):
    fig = plt.figure(figsize=(11.69, 8.27), dpi=300)
    fig.patch.set_facecolor("white")
    fig.add_artist(Rectangle((0.012, 0.017), 0.976, 0.966, transform=fig.transFigure,
                             fill=False, lw=1.2, ec="#33393e"))
    fig.text(0.030, 0.935, title, fontsize=24, fontweight="bold", color=INK, va="center")
    fig.text(0.030, 0.885, subtitle, fontsize=11.5, color=GREY, va="center")
    fig.add_artist(plt.Line2D([0.030, 0.972], [0.855, 0.855], transform=fig.transFigure, lw=0.9, color="#33393e"))
    return fig


def map_axes(fig, rect, xlim, ylim):
    ax = fig.add_axes(rect)
    ax.set_facecolor(MAPBG)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#33393e"); s.set_linewidth(0.9)
    return ax


def graticule_labels(ax, lon_step=2, lat_step=2, fs=7, sides="tblr", fmt_dec=False):
    """Degree labels where meridians/parallels cross the UTM frame, on all four sides."""
    ax.set_xlabel(""); ax.set_ylabel("")
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    def lab_lon(v):
        return (f"{v:.1f}" if fmt_dec else f"{v:g}") + "°E"
    def lab_lat(v):
        return (f"{v:.1f}" if fmt_dec else f"{v:g}") + "°N"
    # longitudes along top/bottom
    for side, yy in (("b", y0), ("t", y1)):
        if side not in sides: continue
        lonA, _ = to_ll.transform(x0, yy); lonB, _ = to_ll.transform(x1, yy)
        for lon in np.arange(np.ceil(lonA / lon_step) * lon_step, lonB + 1e-9, lon_step):
            xs = np.linspace(x0, x1, 2000)
            lons, _ = to_ll.transform(xs, np.full_like(xs, yy))
            x = np.interp(lon, lons, xs)
            tick = 0.006 * (y1 - y0)
            if side == "b":
                ax.plot([x, x], [y0, y0 - tick], color="#33393e", lw=0.6, clip_on=False)
                ax.text(x, y0 - 2.6 * tick, lab_lon(lon), ha="center", va="top", fontsize=fs, color=GREY)
            else:
                ax.plot([x, x], [y1, y1 + tick], color="#33393e", lw=0.6, clip_on=False)
                ax.text(x, y1 + 2.6 * tick, lab_lon(lon), ha="center", va="bottom", fontsize=fs, color=GREY)
    for side, xx in (("l", x0), ("r", x1)):
        if side not in sides: continue
        _, latA = to_ll.transform(xx, y0); _, latB = to_ll.transform(xx, y1)
        for lat in np.arange(np.ceil(latA / lat_step) * lat_step, latB + 1e-9, lat_step):
            ys = np.linspace(y0, y1, 2000)
            _, lats = to_ll.transform(np.full_like(ys, xx), ys)
            y = np.interp(lat, lats, ys)
            tick = 0.006 * (x1 - x0)
            if side == "l":
                ax.plot([x0, x0 - tick], [y, y], color="#33393e", lw=0.6, clip_on=False)
                ax.text(x0 - 2.2 * tick, y, lab_lat(lat), ha="right", va="center", fontsize=fs, color=GREY)
            else:
                ax.plot([x1, x1 + tick], [y, y], color="#33393e", lw=0.6, clip_on=False)
                ax.text(x1 + 2.2 * tick, y, lab_lat(lat), ha="left", va="center", fontsize=fs, color=GREY)


def north_arrow(ax, fx=0.94, fy=0.88, size=0.075):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    cx = x0 + fx * (x1 - x0); cy = y0 + fy * (y1 - y0)
    h = size * (y1 - y0); w = h * 0.32
    ax.add_patch(MplPoly([[cx, cy + h / 2], [cx - w, cy - h / 2], [cx, cy - h * 0.25]], closed=True,
                         fc="#1f2a33", ec="#1f2a33", lw=0.6, zorder=20))
    ax.add_patch(MplPoly([[cx, cy + h / 2], [cx + w, cy - h / 2], [cx, cy - h * 0.25]], closed=True,
                         fc="white", ec="#1f2a33", lw=0.6, zorder=20))
    ax.text(cx, cy + h / 2 + 0.012 * (y1 - y0), "N", ha="center", va="bottom", fontsize=10,
            fontweight="bold", color=INK, zorder=20)


def scale_bar(ax, length_km, step_km, fx=0.03, fy=0.04, fs=7.5, h_frac=0.009):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    bx = x0 + fx * (x1 - x0); by = y0 + fy * (y1 - y0); h = h_frac * (y1 - y0)
    n = int(length_km / step_km)
    for i in range(n):
        ax.add_patch(Rectangle((bx + i * step_km * 1000, by), step_km * 1000, h,
                               fc="#1f2a33" if i % 2 == 0 else "white", ec="#1f2a33", lw=0.6, zorder=20))
    for i in range(n + 1):
        ax.text(bx + i * step_km * 1000, by + h * 1.6, f"{int(i * step_km)}", ha="center", va="bottom",
                fontsize=fs, color=INK, zorder=20, path_effects=HALO)
    ax.text(bx + n * step_km * 1000 + 0.012 * (x1 - x0), by - h * 0.2, "km", ha="left", va="center",
            fontsize=fs, color=INK, zorder=20, path_effects=HALO)


def legend(fig, x, y, header, items, row=0.0265, box=(0.022, 0.017), fs=10):
    """items: list of (colour, label). Returns y after last row."""
    fig.text(x, y, header, fontsize=11, fontweight="bold", color="black", va="center")
    yy = y - 0.03
    for col, lab in items:
        fig.add_artist(Rectangle((x, yy - box[1] / 2), box[0], box[1], transform=fig.transFigure,
                                 fc=col, ec="#9aa3aa", lw=0.5))
        fig.text(x + box[0] + 0.009, yy, lab, fontsize=fs, color="black", va="center")
        yy -= row
    return yy


def paragraph(fig, x, y, lines, fs=9.5, step=0.0285):
    for i, ln in enumerate(lines):
        fig.text(x, y - i * step, ln, fontsize=fs, color="#3a444c", va="center")


def credits(fig, x, y, data_lines, author_line, proj_line):
    yy = y
    for ln in data_lines:
        fig.text(x, yy, ln, fontsize=7, color=LIGHT, va="center"); yy -= 0.021
    yy -= 0.016
    fig.text(x, yy, author_line, fontsize=7, color=LIGHT, va="center"); yy -= 0.017
    fig.text(x, yy, proj_line, fontsize=7, color=LIGHT, va="center")

# ---- set layouts ----
import os, sys
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe

D = os.environ.get("DATA_DIR", r"C:\GIS\GEE_MapGallery_06_ForestLoss")
OUT = sys.argv[1] if len(sys.argv) > 1 else "maps"
os.makedirs(OUT, exist_ok=True)
DATE = "March 2025"
CRED = ["Data: Hansen/UMD Global Forest Change v1.12 (30 m), 2001–2024,",
        "processed in Google Earth Engine. Forest = ≥30 % tree cover in 2000.",
        "Boundaries: FAO GAUL 2015 (level 1)."]
HALO = [pe.withStroke(linewidth=2, foreground="white")]
FOCUS = ["Cross River", "Ondo", "Edo"]
MINF = 100

gdf = gpd.read_file(f"{D}/forest_loss_by_state.shp").to_crs(UTM)
tab = pd.read_csv(f"{D}/forest_loss_by_state.csv")
gdf = gdf[["ADM1_NAME", "geometry"]].merge(tab, on="ADM1_NAME")
nga = gdf.dissolve()
YRS = [c for c in tab.columns if c.startswith("l2")]
annual = tab[YRS].sum()
totloss = gdf.loss_km2.sum(); totf = gdf.f2000_km2.sum()
forested = gdf.f2000_km2 >= MINF
minx, miny, maxx, maxy = nga.total_bounds
px = 0.03 * (maxx - minx)
NX, NY = (minx - px, maxx + px), (miny - px, maxy + px)


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300)
    fig.savefig(f"{OUT}/{name}.pdf", dpi=300)
    plt.close(fig)
    print("saved", name)


def national_base(title, sub):
    fig = page(title, sub)
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], NX, NY)
    return fig, ax


def finish_national(fig, ax):
    gdf.boundary.plot(ax=ax, color="#8f989f", lw=0.45, zorder=3)
    nga.boundary.plot(ax=ax, color="#2b3238", lw=1.0, zorder=5)
    ax.set_xlim(*NX); ax.set_ylim(*NY)
    graticule_labels(ax, 2, 2, fs=7)
    north_arrow(ax, fx=0.94, fy=0.89)
    scale_bar(ax, 300, 100, fx=0.03, fy=0.04)
    credits(fig, 0.690, 0.150, CRED, f"Map: Progress Peter Akpan · {DATE}", "Projection: WGS 1984 UTM Zone 32N")


def hatch_low(ax):
    low = gdf[~forested]
    low.plot(ax=ax, color=LAND, edgecolor="none", zorder=1)
    low.plot(ax=ax, facecolor="none", edgecolor="#c4c8cb", hatch="////", lw=0, zorder=2)
    return len(low)


def hatch_swatch(fig, yy):
    fig.add_artist(Rectangle((0.700, yy + 0.0265 - 0.0085), 0.022, 0.017, transform=fig.transFigure,
                             fc="none", ec="#c4c8cb", hatch="////", lw=0))


def label_states(ax, fmt, names=FOCUS):
    for _, r in gdf[forested].iterrows():
        p = r.geometry.representative_point()
        if r.ADM1_NAME in names:
            ax.text(p.x, p.y + 9000, r.ADM1_NAME, ha="center", va="bottom", fontsize=7.5, fontweight="bold",
                    color=INK, zorder=8, path_effects=HALO)
        ax.text(p.x, p.y, fmt(r), ha="center", va="center", fontsize=6.3, color=INK, zorder=8, path_effects=HALO)


def mini_bars(fig, rect, x, y, title, hi=None, col="#e4a07a", hicol="#bb3e2c", ticks=None):
    cax = fig.add_axes(rect)
    cax.bar(x, y, width=0.72, color=[hicol if v == hi else col for v in x])
    for s in ["top", "right"]: cax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: cax.spines[s].set_color("#9aa3aa"); cax.spines[s].set_linewidth(0.6)
    cax.tick_params(labelsize=6.3, colors=GREY, length=2, width=0.5)
    if ticks is not None: cax.set_xticks(ticks)
    cax.set_title(title, fontsize=7.5, color=GREY, loc="left", pad=3)
    return cax


# ---------------- Map 1: % lost ----------------
def map1():
    BINS = [0, 5, 10, 15, 20, 30, 101]
    LABS = ["Under 5 %", "5–10 %", "10–15 %", "15–20 %", "20–30 %", "30 % or more"]
    COLS = ["#fff1c1", "#fdd08a", "#f8a35b", "#e4703d", "#bb3e2c", "#6e1b1b"]
    cls = pd.cut(gdf.pct_lost, BINS, right=False, labels=False)
    fig, ax = national_base("Where Nigeria's Forests Fell",
                            "Forest loss by state, 2001–2024 · share of year-2000 forest (≥30 % tree cover) cleared")
    nlow = hatch_low(ax)
    for k, c in enumerate(COLS):
        sub = gdf[forested & (cls == k)]
        if len(sub): sub.plot(ax=ax, color=c, edgecolor="none", zorder=2)
    gdf[gdf.ADM1_NAME.isin(FOCUS)].boundary.plot(ax=ax, color=INK, lw=1.4, zorder=4)
    label_states(ax, lambda r: f"{r.pct_lost:.0f}%")
    items = []
    for k, (lab, c) in enumerate(zip(LABS, COLS)):
        sub = gdf[forested & (cls == k)]
        items.append((c, f"{lab}  ({len(sub)} states, {100 * sub.loss_km2.sum() / totloss:.1f}% of loss)"))
    items.append((LAND, f"Under {MINF} km² of forest in 2000  ({nlow} states)"))
    yy = legend(fig, 0.700, 0.79, "Forest lost, 2001–2024", items)
    hatch_swatch(fig, yy)
    edo = gdf.set_index("ADM1_NAME").loc["Edo"]
    big = gdf.sort_values("f2000_km2", ascending=False).iloc[0]
    peak = annual.idxmax()
    paragraph(fig, 0.690, yy - 0.03, [
        f"Nigeria lost {totloss:,.0f} km² of forest by 2024,",
        f"{100 * totloss / totf:.1f}% of the forest it had in 2000.",
        f"Edo lost {edo.pct_lost:.1f}%, the most of any state with",
        "over 5,000 km² of forest.",
        f"{big.ADM1_NAME} held the most forest in 2000 ({big.f2000_km2:,.0f} km²).",
        f"Clearing sped up after 2016; {peak[1:]} was the peak year.",
        "Bold outlines: Cross River, Ondo and Edo."])
    x = np.arange(2001, 2025)
    mini_bars(fig, [0.700, 0.205, 0.255, 0.105], x, annual.values, "Forest lost per year (km²)",
              hi=int(peak[1:]), ticks=[2001, 2006, 2011, 2016, 2021, 2024])
    finish_national(fig, ax)
    save(fig, "MG06_Map1_PercentLost")


# ---------------- Map 2: km2 lost ----------------
def map2():
    BINS = [0, 50, 250, 500, 1000, 1500, 1e9]
    LABS = ["Under 50 km²", "50–250 km²", "250–500 km²", "500–1,000 km²", "1,000–1,500 km²", "1,500 km² or more"]
    COLS = ["#f3eee2", "#e6d3a8", "#d1a865", "#b07431", "#7d4a1d", "#4a2a10"]
    cls = pd.cut(gdf.loss_km2, BINS, right=False, labels=False)
    fig, ax = national_base("How Much Forest Each State Lost",
                            "Forest cleared by state, 2001–2024 · square kilometres of year-2000 forest lost")
    for k, c in enumerate(COLS):
        sub = gdf[cls == k]
        if len(sub): sub.plot(ax=ax, color=c, edgecolor="none", zorder=2)
    top = gdf.sort_values("loss_km2", ascending=False).head(8).ADM1_NAME.tolist()
    for _, r in gdf[gdf.loss_km2 >= 250].iterrows():
        p = r.geometry.representative_point()
        dark = r.loss_km2 >= 1000
        ax.text(p.x, p.y + 8000, r.ADM1_NAME, ha="center", va="bottom", fontsize=6.6, fontweight="bold",
                color=INK, zorder=8, path_effects=HALO)
        ax.text(p.x, p.y - 2000, f"{r.loss_km2:,.0f}", ha="center", va="top", fontsize=6.3, color=INK, zorder=8,
                path_effects=HALO)
    items = []
    for k, (lab, c) in enumerate(zip(LABS, COLS)):
        sub = gdf[cls == k]
        items.append((c, f"{lab}  ({len(sub)} states, {100 * sub.loss_km2.sum() / totloss:.1f}% of loss)"))
    yy = legend(fig, 0.700, 0.79, "Forest lost, 2001–2024", items, fs=9.3)
    s = gdf.sort_values("loss_km2", ascending=False)
    t3 = s.head(3)
    t5share = 100 * s.head(5).loss_km2.sum() / totloss
    paragraph(fig, 0.690, yy - 0.03, [
        f"{t3.iloc[0].ADM1_NAME} lost the most forest: {t3.iloc[0].loss_km2:,.0f} km².",
        f"{t3.iloc[1].ADM1_NAME} ({t3.iloc[1].loss_km2:,.0f} km²) and {t3.iloc[2].ADM1_NAME} ({t3.iloc[2].loss_km2:,.0f} km²) follow.",
        f"Five states account for {t5share:.0f}% of the national loss.",
        "Most clearing sits in the southern forest belt,",
        "from Ogun to Cross River, plus Taraba.",
        "Labels: states that lost 250 km² or more."])
    t10 = s.head(10).iloc[::-1]
    cax = fig.add_axes([0.765, 0.200, 0.19, 0.175])
    cax.barh(t10.ADM1_NAME, t10.loss_km2, color="#b07431", height=0.65)
    for sp in ["top", "right"]: cax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: cax.spines[sp].set_color("#9aa3aa"); cax.spines[sp].set_linewidth(0.6)
    cax.tick_params(labelsize=6.2, colors=GREY, length=2, width=0.5)
    cax.set_title("Top ten states, km² lost", fontsize=7.5, color=GREY, loc="left", pad=3)
    finish_national(fig, ax)
    save(fig, "MG06_Map2_AreaLost")


# ---------------- Map 3: peak year ----------------
def map3():
    yr = tab.set_index("ADM1_NAME")[YRS]
    peak = yr.idxmax(axis=1).str[1:].astype(int)
    gdf["peak"] = gdf.ADM1_NAME.map(peak)
    BINS = [2001, 2005, 2009, 2013, 2017, 2021, 2025]
    LABS = ["2001–2004", "2005–2008", "2009–2012", "2013–2016", "2017–2020", "2021–2024"]
    COLS = ["#d8e6c9", "#a7cba0", "#6fae8a", "#3d8a7c", "#1f6170", "#173b5c"]
    cls = pd.cut(gdf.peak, BINS, right=False, labels=False)
    fig, ax = national_base("When Each State's Forest Fell Fastest",
                            "Peak year of forest loss by state, 2001–2024 · year with the most forest cleared")
    nlow = hatch_low(ax)
    for k, c in enumerate(COLS):
        sub = gdf[forested & (cls == k)]
        if len(sub): sub.plot(ax=ax, color=c, edgecolor="none", zorder=2)
    for _, r in gdf[forested].iterrows():
        p = r.geometry.representative_point()
        dark = r.peak >= 2013
        ax.text(p.x, p.y, f"{int(r.peak)}", ha="center", va="center", fontsize=6.3, color=INK, zorder=8,
                path_effects=HALO)
    items = []
    for k, (lab, c) in enumerate(zip(LABS, COLS)):
        sub = gdf[forested & (cls == k)]
        items.append((c, f"{lab}  ({len(sub)} state{'' if len(sub) == 1 else 's'})"))
    items.append((LAND, f"Under {MINF} km² of forest in 2000  ({nlow} states)"))
    yy = legend(fig, 0.700, 0.79, "Peak year of loss", items)
    hatch_swatch(fig, yy)
    f = gdf[forested]
    late = int((f.peak >= 2017).sum())
    p17 = int((f.peak == 2017).sum())
    paragraph(fig, 0.690, yy - 0.03, [
        f"{late} of {len(f)} forested states lost the most forest",
        "in a single year after 2016.",
        f"{p17} states peaked in 2017, the worst year nationally",
        f"({annual['l2017']:,.0f} km² cleared).",
        f"{int((f.peak < 2009).sum())} states peaked early, before 2009.",
        "Labels: each state's peak year."])
    x = np.arange(2001, 2025)
    counts = [int((f.peak == v).sum()) for v in x]
    mini_bars(fig, [0.700, 0.205, 0.255, 0.105], x, counts, "States peaking in each year",
              hi=2017, col="#6fae8a", hicol="#1f6170", ticks=[2001, 2006, 2011, 2016, 2021, 2024])
    finish_national(fig, ax)
    save(fig, "MG06_Map3_PeakYear")


# ---------------- focus-state rasters ----------------
FAC = 4  # 120 m display grid
with rasterio.open(f"{D}/loss_year_focus_states.tif") as r:
    H, W = r.height // FAC, r.width // FAC
    LY = r.read(1, out_shape=(H, W), resampling=Resampling.nearest)
    B = r.bounds
    tr = r.transform * r.transform.scale(r.width / W, r.height / H)
with rasterio.open(f"{D}/forest2000_focus_states.tif") as r:
    F0 = r.read(1, out_shape=(H, W), resampling=Resampling.nearest)
foc = gdf[gdf.ADM1_NAME.isin(FOCUS)]
inside = ~geometry_mask(foc.geometry, out_shape=(H, W), transform=tr)
fx0, fy0, fx1, fy1 = foc.total_bounds
pad = 12000
FXL, FYL = (fx0 - pad, fx1 + pad), (fy0 - pad, fy1 + pad)
fs = foc.set_index("ADM1_NAME")
EXT = (B.left, B.right, B.bottom, B.top)


def focus_base(title, sub):
    fig = page(title, sub)
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], FXL, FYL)
    # other states for context
    gdf[~gdf.ADM1_NAME.isin(FOCUS)].plot(ax=ax, color="#ecebe8", edgecolor="#c3c8cc", lw=0.4, zorder=0)
    return fig, ax


def finish_focus(fig, ax):
    foc.boundary.plot(ax=ax, color=INK, lw=1.1, zorder=5)
    for name, r in fs.iterrows():
        p = r.geometry.representative_point()
        lon, lat = {"Cross River": (8.62, 6.22), "Ondo": (4.78, 6.62), "Edo": (6.1, 6.82)}[name]
        x, y = to_utm.transform(lon, lat)
        ax.text(x, y, name, ha="center", va="center", fontsize=9, fontweight="bold",
                color=INK, zorder=9, path_effects=[pe.withStroke(linewidth=2.6, foreground="white")])
    ax.set_xlim(*FXL); ax.set_ylim(*FYL)
    graticule_labels(ax, 1, 1, fs=7)
    north_arrow(ax, fx=0.95, fy=0.85, size=0.09)
    scale_bar(ax, 100, 25, fx=0.03, fy=0.05)
    credits(fig, 0.690, 0.150, CRED[:2] + ["Display: 30 m pixels shown on a 120 m grid."],
            f"Map: Progress Peter Akpan · {DATE}", "Projection: WGS 1984 UTM Zone 32N")


def map4():
    img = np.zeros((H, W), np.uint8)  # 0 transparent
    img[inside] = 1                                 # not forest in 2000
    img[inside & (F0 == 1)] = 2                     # forest kept
    img[inside & (LY > 0)] = 3                      # lost
    cmap = ListedColormap(["#00000000", "#e6e4dc", "#2f6b3a", "#d9472b"])
    fig, ax = focus_base("The Forests That Remain",
                         "Cross River, Ondo and Edo · year-2000 forest still standing and cleared by 2024")
    m = np.ma.masked_where(img == 0, img)
    ax.imshow(m, extent=EXT, cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest", zorder=2)
    t = fs[["f2000_km2", "loss_km2", "pct_lost"]]
    F, L = t.f2000_km2.sum(), t.loss_km2.sum()
    items = [("#2f6b3a", f"Forest still standing  ({F - L:,.0f} km², {100 * (F - L) / F:.1f}%)"),
             ("#d9472b", f"Cleared 2001–2024  ({L:,.0f} km², {100 * L / F:.1f}%)"),
             ("#e6e4dc", "Not forest in 2000")]
    yy = legend(fig, 0.700, 0.79, "Year-2000 forest, three states", items)
    lines = [f"The three states held {F:,.0f} km² of forest in 2000,"]
    lines += [f"{100 * F / totf:.0f}% of Nigeria's total; {100 * L / totloss:.0f}% of national loss.",
              f"Edo lost {t.loc['Edo', 'pct_lost']:.1f}% ({t.loc['Edo', 'loss_km2']:,.0f} km²) and Ondo {t.loc['Ondo', 'pct_lost']:.1f}%.",
              f"Cross River kept the most: {t.loc['Cross River', 'f2000_km2'] - t.loc['Cross River', 'loss_km2']:,.0f} km²",
              f"still stand ({100 - t.loc['Cross River', 'pct_lost']:.1f}% of its 2000 forest)."]
    paragraph(fig, 0.690, yy - 0.03, lines)
    cax = fig.add_axes([0.735, 0.205, 0.215, 0.12])
    names = ["Cross River", "Ondo", "Edo"]
    kept = [t.loc[n, "f2000_km2"] - t.loc[n, "loss_km2"] for n in names]
    lost = [t.loc[n, "loss_km2"] for n in names]
    cax.barh(names, kept, color="#2f6b3a", height=0.6)
    cax.barh(names, lost, left=kept, color="#d9472b", height=0.6)
    for sp in ["top", "right"]: cax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: cax.spines[sp].set_color("#9aa3aa"); cax.spines[sp].set_linewidth(0.6)
    cax.tick_params(labelsize=6.3, colors=GREY, length=2, width=0.5)
    cax.set_title("Forest kept and lost (km²)", fontsize=7.5, color=GREY, loc="left", pad=3)
    finish_focus(fig, ax)
    save(fig, "MG06_Map4_ForestRemaining")


def map5():
    BIN = [1, 5, 9, 13, 17, 21, 25]
    LABS = ["2001–2004", "2005–2008", "2009–2012", "2013–2016", "2017–2020", "2021–2024"]
    COLS = ["#fde68a", "#f9b44c", "#ef7d2d", "#d9472b", "#a6213a", "#5c1340"]
    img = np.zeros((H, W), np.uint8)
    img[inside] = 1
    img[inside & (F0 == 1)] = 2
    for k in range(6):
        img[inside & (LY >= BIN[k]) & (LY < BIN[k + 1])] = 3 + k
    cmap = ListedColormap(["#00000000", "#e6e4dc", "#b9d3b3"] + COLS)
    fig, ax = focus_base("When the Forest Fell",
                         "Cross River, Ondo and Edo · year each 30 m forest pixel was cleared, 2001–2024")
    m = np.ma.masked_where(img == 0, img)
    ax.imshow(m, extent=EXT, cmap=cmap, vmin=-0.5, vmax=8.5, interpolation="nearest", zorder=2)
    t = fs
    per = [sum(t[f"l{2000 + y}"].sum() for y in range(BIN[k], BIN[k + 1])) for k in range(6)]
    L = sum(per)
    items = [(c, f"{lab}  ({100 * v / L:.1f}% of loss)") for c, lab, v in zip(COLS, LABS, per)]
    items += [("#b9d3b3", "Forest still standing"), ("#e6e4dc", "Not forest in 2000")]
    yy = legend(fig, 0.700, 0.79, "Year cleared", items)
    late = 100 * (per[4] + per[5]) / L
    yrs = t[YRS].sum(); pk = yrs.idxmax()
    paragraph(fig, 0.690, yy - 0.03, [
        f"{late:.0f}% of the clearing in these states happened",
        "after 2016.",
        f"Their worst year was {pk[1:]} ({yrs[pk]:,.0f} km²).",
        "Lighter colours mark early clearing, darker",
        "colours the most recent."])
    x = np.arange(2001, 2025)
    mini_bars(fig, [0.700, 0.205, 0.255, 0.105], x, yrs.values, "Forest lost per year, three states (km²)",
              hi=int(pk[1:]), col="#ef9d6a", hicol="#a6213a", ticks=[2001, 2006, 2011, 2016, 2021, 2024])
    finish_focus(fig, ax)
    save(fig, "MG06_Map5_LossYear")


if __name__ == "__main__":
    for fn in (map1, map2, map3, map4, map5):
        fn()
