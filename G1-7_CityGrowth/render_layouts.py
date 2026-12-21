"""G1-7 How Nigeria's Cities Grew: overview + one page per city."""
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
import os, sys, subprocess
import numpy as np, pandas as pd, rasterio, geopandas as gpd
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Circle, FancyBboxPatch

D = os.environ.get("DATA_DIR", r"C:\GIS\GEE_MapGallery_07_CityGrowth")
OUT = sys.argv[1] if len(sys.argv) > 1 else "maps"
os.makedirs(OUT, exist_ok=True)
DATE = "July 2025"
EPOCHS = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 2030]
COLS = ['#3b0f4f', '#5c1a6b', '#7f2a7a', '#a3307b', '#c43c6e', '#e05a5a', '#ef7f45', '#f6a73a',
        '#f9cd4a', '#fbe98a', '#9fc0dc', '#5d8fbd']
CITIES = [("Abuja", "Abuja", 7.4951, 9.0579, "MG07_Map2_Abuja"),
          ("Kano", "Kano", 8.5920, 12.0022, "MG07_Map3_Kano"),
          ("PortHarcourt", "Port Harcourt", 7.0498, 4.8156, "MG07_Map4_PortHarcourt"),
          ("Onitsha", "Onitsha", 6.7850, 6.1413, "MG07_Map5_Onitsha")]
CRED = ["Data: JRC GHSL P2023A GHS-BUILT-S (100 m),",
        "processed in Google Earth Engine. Built = ≥1,000 m² per cell.",
        "Rings: 30 km from each city centre. Boundaries: FAO GAUL 2015."]
tab = pd.read_csv(f"{D}/built_area_by_epoch.csv")
states = gpd.read_file(os.environ.get("STATES_SHP", os.path.join(os.environ.get("G6_DIR", r"C:\GIS\GEE_MapGallery_06_ForestLoss"), "forest_loss_by_state.shp"))).to_crs(UTM)
cmap = ListedColormap(COLS); norm = BoundaryNorm(np.arange(1972.5, 2035, 5), cmap.N)
R = {}
for key, *_ in CITIES:
    with rasterio.open(f"{D}/first_built_epoch_{key}.tif") as r:
        R[key] = (r.read(1), r.bounds)


def g(c, y):
    return float(tab[(tab.city == c) & (tab.year == y)].built_km2.iloc[0])


def shares(keys):
    cnt = {e: sum(int((R[k][0] == e).sum()) for k in keys) for e in EPOCHS}
    t = sum(cnt.values())
    return {e: 100 * cnt[e] / t for e in EPOCHS}


def legend_items(sh):
    out = []
    for e, c in zip(EPOCHS, COLS):
        lab = "1975 or earlier" if e == 1975 else str(e)
        if e >= 2025: lab += " (modelled)"
        p = sh[e]
        out.append((c, f"{lab}  ({p:.1f}% of built cells)" if p >= 0.1 else f"{lab}  (<0.1% of built cells)"))
    out.append((LAND, "Not built by 2030"))
    return out


def draw_city(ax, key, lon, lat, half=31500, label=None, small=True):
    a, b = R[key]
    cx, cy = to_utm.transform(lon, lat)
    ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half)
    ax.add_patch(Circle((cx, cy), 30000, fc=LAND, ec="none", zorder=1))
    ax.imshow(np.ma.masked_where(a == 0, a), extent=(b.left, b.right, b.bottom, b.top), cmap=cmap, norm=norm,
              interpolation="nearest", zorder=2)
    n0 = len(ax.collections)
    states.boundary.plot(ax=ax, color="#7d868d", lw=0.5 if small else 0.8, zorder=3)
    clip = Circle((cx, cy), 30000, transform=ax.transData, fc="none", ec="none"); ax.add_patch(clip)
    for coll in ax.collections[n0:]: coll.set_clip_path(clip)
    ax.add_patch(Circle((cx, cy), 30000, fc="none", ec="#33393e", lw=0.9 if small else 1.2, zorder=4))
    ax.plot(cx, cy, marker="+", color=INK, ms=6 if small else 9, mew=0.9, zorder=5)
    ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half)
    return cx, cy


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300); fig.savefig(f"{OUT}/{name}.pdf", dpi=300)
    plt.close(fig); print("saved", name)


def overview():
    fig = page("How Nigeria's Cities Grew",
               "First-built epoch, 1975–2030 · built-up land within 30 km of four city centres")
    W, H = 0.231, 0.3265
    pos = [(0.068, 0.470), (0.360, 0.470), (0.068, 0.085), (0.360, 0.085)]
    for i, (key, label, lon, lat, _) in enumerate(CITIES):
        ax = map_axes(fig, [pos[i][0], pos[i][1], W, H], (0, 1), (0, 1))
        draw_city(ax, key, lon, lat)
        graticule_labels(ax, 0.2, 0.2, fs=6, fmt_dec=True)
        ax.add_patch(FancyBboxPatch((0.02, 0.835), 0.63, 0.145, transform=ax.transAxes, boxstyle="round,pad=0.005",
                                    fc="white", ec="#c9cfd4", lw=0.5, alpha=0.93, zorder=6))
        ax.text(0.04, 0.955, label, transform=ax.transAxes, fontsize=10.5, fontweight="bold", color=INK, va="top", zorder=7)
        ax.text(0.04, 0.885, f"{g(key,1975):.0f} → {g(key,2020):.0f} km² built (1975–2020)", transform=ax.transAxes,
                fontsize=7, color=GREY, va="top", zorder=7)
        if i == 1: north_arrow(ax, fx=0.92, fy=0.86, size=0.12)
        if i == 2: scale_bar(ax, 20, 10, fx=0.035, fy=0.035, fs=6.5, h_frac=0.016)
    yy = legend(fig, 0.700, 0.79, "First built", legend_items(shares([c[0] for c in CITIES])), row=0.0245)
    paragraph(fig, 0.690, yy - 0.025, [
        f"Abuja's built-up land grew about {g('Abuja',2020)/g('Abuja',1975):.0f}-fold, from",
        f"{g('Abuja',1975):.0f} km² in 1975 to {g('Abuja',2020):.0f} km² in 2020.",
        f"Kano grew {g('Kano',2020)/g('Kano',1975):.1f}×, Port Harcourt {g('PortHarcourt',2020)/g('PortHarcourt',1975):.1f}×"
        f" and Onitsha {g('Onitsha',2020)/g('Onitsha',1975):.1f}×.",
        "Onitsha's 30 km ring holds the most built land.",
        "2025 and 2030 are GHSL projections."])
    credits(fig, 0.690, 0.168, CRED, f"Map: Progress Peter Akpan · {DATE}", "Projection: WGS 1984 UTM Zone 32N")
    save(fig, "MG07_Map1_FourCities")


TITLES = {"Abuja": "Abuja: A Capital Built in a Generation",
          "Kano": "Kano: The Old City Spreads Out",
          "PortHarcourt": "Port Harcourt: Growth Between the Creeks",
          "Onitsha": "Onitsha: A Ring of Towns Fills In"}


def city_page(key, label, lon, lat, name):
    fig = page(TITLES[key], f"{label} · first-built epoch of every 100 m cell within 30 km of the centre, 1975–2030")
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], (0, 1), (0, 1))
    draw_city(ax, key, lon, lat, half=31500, small=False)
    graticule_labels(ax, 0.1, 0.1, fs=7, fmt_dec=True)
    north_arrow(ax, fx=0.93, fy=0.88, size=0.09)
    scale_bar(ax, 20, 5, fx=0.035, fy=0.035, fs=7, h_frac=0.011)
    yy = legend(fig, 0.700, 0.79, "First built", legend_items(shares([key])), row=0.0235, fs=9.5)
    r = tab[tab.city == key].set_index("year").built_km2
    inc = r.diff().loc[1980:2020]
    fast = int(inc.idxmax())
    post = 100 * (r[2020] - r[2000]) / r[2020]
    paragraph(fig, 0.690, yy - 0.022, [
        f"Built-up land: {r[1975]:.0f} km² (1975) → {r[2020]:.0f} km² (2020),",
        f"{r[2020] / r[1975]:.1f}× larger; {post:.0f}% of 2020's built land is newer than 2000.",
        f"Fastest five years: {fast - 5}–{fast} (+{inc.max():.0f} km²).",
        f"GHSL projects {r[2030]:.0f} km² by 2030 (modelled)."], fs=9, step=0.026)
    cax = fig.add_axes([0.715, 0.205, 0.24, 0.10])
    x = np.array(EPOCHS)
    cax.bar(x, r.values, width=3.4, color=[COLS[i] for i in range(len(x))])
    for s in ["top", "right"]: cax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: cax.spines[s].set_color("#9aa3aa"); cax.spines[s].set_linewidth(0.6)
    cax.tick_params(labelsize=6.2, colors=GREY, length=2, width=0.5)
    cax.set_xticks([1975, 1990, 2005, 2020, 2030])
    cax.set_title("Built-up area within 30 km (km²)", fontsize=7.5, color=GREY, loc="left", pad=3)
    credits(fig, 0.690, 0.168, CRED, f"Map: Progress Peter Akpan · {DATE}", "Projection: WGS 1984 UTM Zone 32N")
    save(fig, name)


if __name__ == "__main__":
    overview()
    for c in CITIES:
        city_page(*c)
