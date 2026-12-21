import os, sys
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
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Rectangle, ConnectionPatch

D = os.environ.get("DATA_DIR", r"C:\GIS\GEE_MapGallery_08_LandCover")
OUT = sys.argv[1] if len(sys.argv) > 1 else "maps"
os.makedirs(OUT, exist_ok=True)
leg = pd.read_csv(f"{D}/legend.csv")
CODES = leg.code.tolist(); COLS = leg.colour.tolist(); NAMES = leg.name.tolist()
lut = np.zeros(256, dtype=np.uint8)
for i, c in enumerate(CODES): lut[c] = i + 1
cmap = ListedColormap([MAPBG] + COLS)
norm = BoundaryNorm(np.arange(-0.5, len(CODES) + 1.5), cmap.N)

# national shares
if os.path.exists(f"{D}/landcover_national.csv"):
    nat = pd.read_csv(f"{D}/landcover_national.csv").set_index("code").pct
else:
    st = pd.read_csv(f"{D}/landcover_by_state.csv")
    s = st[[f"c{c}" for c in CODES]].sum()
    nat = pd.Series((100 * s / s.sum()).values, index=CODES)

states = gpd.read_file(os.environ.get("STATES_SHP", os.path.join(os.environ.get("G6_DIR", r"C:\GIS\GEE_MapGallery_06_ForestLoss"), "forest_loss_by_state.shp"))).to_crs(UTM)
nga = states.dissolve()

with rasterio.open(f"{D}/worldcover_nigeria_300m_preview.tif") as r:
    a = r.read(1); b = r.bounds
with rasterio.open(f"{D}/worldcover_portharcourt_10m.tif") as r:
    ph = r.read(1); pb = r.bounds


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=300); fig.savefig(f"{OUT}/{name}.pdf", dpi=300)
    plt.close(fig); print("saved", name)


def map1():
    fig = page("Nigeria at 10 m", "Land cover, 2021 · ESA WorldCover classes, with Port Harcourt at full 10 m resolution")
    minx, miny, maxx, maxy = nga.total_bounds
    px = 0.03 * (maxx - minx)
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], (minx - px, maxx + px), (miny - px, maxy + px))
    ax.imshow(lut[a], extent=(b.left, b.right, b.bottom, b.top), cmap=cmap, norm=norm, interpolation="nearest", zorder=1)
    states.boundary.plot(ax=ax, color="#3d454b", lw=0.35, alpha=0.6, zorder=3)
    nga.boundary.plot(ax=ax, color="#2b3238", lw=1.0, zorder=4)
    ax.add_patch(Rectangle((pb.left, pb.bottom), pb.right - pb.left, pb.top - pb.bottom, fc="none", ec="black", lw=1.2, zorder=6))
    ax.set_xlim(minx - px, maxx + px); ax.set_ylim(miny - px, maxy + px)
    graticule_labels(ax, 2, 2, fs=7)
    north_arrow(ax, fx=0.94, fy=0.89)
    scale_bar(ax, 300, 100, fx=0.03, fy=0.04)

    # inset, inside the map frame over empty ground to the south-east
    iax = fig.add_axes([0.503, 0.118, 0.124, 0.175])
    iax.imshow(lut[ph], extent=(pb.left, pb.right, pb.bottom, pb.top), cmap=cmap, norm=norm, interpolation="nearest")
    iax.set_xlim(pb.left, pb.right); iax.set_ylim(pb.bottom, pb.top); iax.set_aspect("equal")
    iax.set_xticks([]); iax.set_yticks([])
    for s in iax.spines.values(): s.set_color("black"); s.set_linewidth(1.1)
    graticule_labels(iax, 0.1, 0.1, fs=5.5, sides="tl", fmt_dec=True)
    scale_bar(iax, 10, 5, fx=0.06, fy=0.05, fs=5.5, h_frac=0.022)
    iax.text(0.0, 1.0, "", transform=iax.transAxes)
    iax.text(0.04, 0.96, "Port Harcourt\n40 × 40 km at 10 m", transform=iax.transAxes, fontsize=6.3, fontweight="bold",
             color=INK, va="top", linespacing=1.3, zorder=10,
             bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#c9cfd4", lw=0.4, alpha=0.92))
    for (xa, ya), (xb, yb) in [((pb.left, pb.top), (0, 1)), ((pb.right, pb.bottom), (1, 0))]:
        fig.add_artist(ConnectionPatch((xa, ya), (xb, yb), coordsA=ax.transData, coordsB=iax.transAxes,
                                       color="black", lw=0.6, zorder=7))

    def pct(c):
        v = float(nat.get(c, 0))
        return "<0.1%" if 0 < v < 0.1 else ("0%" if v == 0 else f"{v:.1f}%")
    items = [(col, f"{n}  ({pct(c)} of land)") for c, n, col in zip(CODES, NAMES, COLS)]
    yy = legend(fig, 0.700, 0.79, "Land cover 2021", items, row=0.0245)

    # inset numbers as printed in the GEE Console (km2)
    lines = [f"Cropland covers {nat[40]:.1f}% of Nigeria, grassland {nat[30]:.1f}%",
             f"and tree cover {nat[10]:.1f}%; built-up land is {nat[50]:.1f}%.",
             "Around Port Harcourt, mangroves (397 km²) and",
             "trees (441 km²) still outweigh built-up land (326 km²).",
             "No snow/ice or moss/lichen occurs in Nigeria."]
    paragraph(fig, 0.690, yy - 0.025, lines)
    credits(fig, 0.690, 0.150,
            ["Data: ESA WorldCover v200 (2021, 10 m), processed in Google",
             "Earth Engine; national view downsampled to 300 m for print.",
             "Boundaries: FAO GAUL 2015 (level 1)."],
            "Map: Progress Peter Akpan · October 2026", "Projection: WGS 1984 UTM Zone 32N")
    save(fig, "MG08_Map1_NationalLandCover")

CRED = ["Data: ESA WorldCover v200 (2021, 10 m), processed in Google",
        "Earth Engine; class areas summed per state at native 10 m.",
        "Boundaries: FAO GAUL 2015 (level 1)."]
HALO = [pe.withStroke(linewidth=2, foreground="white")] if False else None
import matplotlib.patheffects as pe
HALO = [pe.withStroke(linewidth=2, foreground="white")]
st = pd.read_csv(f"{D}/landcover_by_state.csv")
KEYS = [f"c{c}" for c in CODES]
st["tot"] = st[KEYS].sum(axis=1)
for k in KEYS: st["p" + k] = 100 * st[k] / st.tot
st["dom"] = st[KEYS].idxmax(axis=1).str[1:].astype(int)
st["domp"] = st.apply(lambda r: r["pc%d" % r.dom], axis=1)
S = states[["ADM1_NAME", "geometry"]].merge(st, on="ADM1_NAME")
minx, miny, maxx, maxy = nga.total_bounds
px = 0.03 * (maxx - minx)
NAMES_BY = dict(zip(CODES, NAMES)); COL_BY = dict(zip(CODES, COLS))


def nat_frame(title, sub):
    fig = page(title, sub)
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], (minx - px, maxx + px), (miny - px, maxy + px))
    return fig, ax


def nat_finish(fig, ax):
    S.boundary.plot(ax=ax, color="#59626a", lw=0.5, zorder=3)
    nga.boundary.plot(ax=ax, color="#2b3238", lw=1.0, zorder=4)
    ax.set_xlim(minx - px, maxx + px); ax.set_ylim(miny - px, maxy + px)
    graticule_labels(ax, 2, 2, fs=7)
    north_arrow(ax, fx=0.94, fy=0.89)
    scale_bar(ax, 300, 100, fx=0.03, fy=0.04)
    credits(fig, 0.690, 0.150, CRED, "Map: Progress Peter Akpan · October 2026", "Projection: WGS 1984 UTM Zone 32N")


def map2():
    fig = page("Port Harcourt at 10 m",
               "Land cover, 2021 · a 40 × 40 km window on the Rivers State capital at full WorldCover resolution")
    ax = map_axes(fig, [0.05, 0.098, 0.587, 0.688], (pb.left, pb.right), (pb.bottom, pb.top))
    ax.imshow(lut[ph], extent=(pb.left, pb.right, pb.bottom, pb.top), cmap=cmap, norm=norm, interpolation="nearest")
    ax.set_xlim(pb.left, pb.right); ax.set_ylim(pb.bottom, pb.top)
    graticule_labels(ax, 0.1, 0.1, fs=7, fmt_dec=True)
    north_arrow(ax, fx=0.94, fy=0.88, size=0.08)
    scale_bar(ax, 10, 2, fx=0.035, fy=0.035, fs=7, h_frac=0.011)
    cx, cy = to_utm.transform(7.0498, 4.8156)
    ax.plot(cx, cy, marker="+", color="black", ms=10, mew=1.2, zorder=6)
    u, c = np.unique(ph, return_counts=True); area = dict(zip(u.tolist(), (c * 1e-4).tolist()))
    tot = sum(v for k, v in area.items() if k in CODES)
    present = [k for k in CODES if area.get(k, 0) > 0]
    items = [(COL_BY[k], f"{NAMES_BY[k]}  ({area[k]:,.0f} km², {100 * area[k] / tot:.1f}%)" if area[k] >= 1
              else f"{NAMES_BY[k]}  (<1 km², {100 * area[k] / tot:.1f}%)") for k in present]
    yy = legend(fig, 0.700, 0.79, "Land cover 2021", items)
    paragraph(fig, 0.690, yy - 0.03, [
        "The built-up core (red) spreads north and east,",
        "away from the tidal creeks.",
        "Mangroves still line the creeks to the south,",
        "with tree cover and grassland on the inland side.",
        "+ marks the city centre used for the window."])
    credits(fig, 0.690, 0.150, ["Data: ESA WorldCover v200 (2021, 10 m), processed in",
                                "Google Earth Engine; shown at full 10 m.", "Areas: 10 m pixel counts in the window."],
            "Map: Progress Peter Akpan · October 2026", "Projection: WGS 1984 UTM Zone 32N")
    save(fig, "MG08_Map2_PortHarcourt10m")


def map3():
    fig, ax = nat_frame("Each State's Main Land Cover",
                        "Largest land-cover class by state, 2021 · ESA WorldCover at 10 m")
    for code in sorted(S.dom.unique()):
        S[S.dom == code].plot(ax=ax, color=COL_BY[code], edgecolor="none", zorder=2)
    for _, r in S.iterrows():
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, f"{r.domp:.0f}%", ha="center", va="center", fontsize=6.3, color=INK, zorder=8,
                path_effects=HALO)
    cnt = S.dom.value_counts()
    items = [(COL_BY[k], f"{NAMES_BY[k]}  ({cnt[k]} state{'' if cnt[k] == 1 else 's'})") for k in CODES if k in cnt]
    yy = legend(fig, 0.700, 0.79, "Largest class", items)
    nt = S[S.dom == 10]; nc = S[S.dom == 40]
    paragraph(fig, 0.690, yy - 0.03, [
        f"Tree cover leads in {len(nt)} states, mostly in the south;",
        f"cropland leads in {len(nc)}, mostly across the north.",
        f"Jigawa has the highest cropland share ({S.set_index('ADM1_NAME').loc['Jigawa','pc40']:.0f}%);",
        f"Ondo the highest tree-cover share ({S.set_index('ADM1_NAME').loc['Ondo','pc10']:.0f}%).",
        "Labels: share of the state in its largest class."])
    nat_finish(fig, ax)
    save(fig, "MG08_Map3_MainClassByState")


def map4():
    BINS = [0, 10, 20, 35, 50, 65, 101]
    LABS = ["Under 10 %", "10–20 %", "20–35 %", "35–50 %", "50–65 %", "65 % or more"]
    PAL = ["#fbeefb", "#f5d2f5", "#eeb0ef", "#e38ae6", "#c85fd0", "#8f2f9b"]
    cls = pd.cut(S.pc40, BINS, right=False, labels=False)
    fig, ax = nat_frame("Where Nigeria Farms",
                        "Cropland share of each state, 2021 · ESA WorldCover cropland class at 10 m")
    for k, c in enumerate(PAL):
        sub = S[cls == k]
        if len(sub): sub.plot(ax=ax, color=c, edgecolor="none", zorder=2)
    for _, r in S.iterrows():
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, f"{r.pc40:.0f}%", ha="center", va="center", fontsize=6.3, color=INK, zorder=8,
                path_effects=HALO)
    items = []
    for k, (lab, c) in enumerate(zip(LABS, PAL)):
        sub = S[cls == k]
        items.append((c, f"{lab}  ({len(sub)} state{'' if len(sub) == 1 else 's'}, {sub.c40.sum():,.0f} km²)"))
    yy = legend(fig, 0.700, 0.79, "Cropland share", items)
    top = S.sort_values("pc40", ascending=False).head(3)
    paragraph(fig, 0.690, yy - 0.03, [
        f"Cropland covers {S.c40.sum():,.0f} km², {100 * S.c40.sum() / S.tot.sum():.1f}% of Nigeria.",
        f"The north-west leads: {top.iloc[0].ADM1_NAME} ({top.iloc[0].pc40:.0f}%), {top.iloc[1].ADM1_NAME} ({top.iloc[1].pc40:.0f}%)",
        f"and {top.iloc[2].ADM1_NAME} ({top.iloc[2].pc40:.0f}%).",
        "The forested south has the least: 15 states",
        f"are under 10%. Borno, mostly grassland, has {S.set_index('ADM1_NAME').loc['Borno','pc40']:.0f}%.",
        "Labels: cropland share of each state."])
    nat_finish(fig, ax)
    save(fig, "MG08_Map4_CroplandShare")


if __name__ == "__main__":
    for fn in (map1, map2, map3, map4):
        fn()
