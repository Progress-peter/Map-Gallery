"""Render ArcGIS-Pro-style layout previews for MapGallery G1-3 from the real exports."""
import numpy as np, geopandas as gpd, rasterio
from rasterio.warp import reproject, Resampling, calculate_default_transform
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import ListedColormap, BoundaryNorm, LinearSegmentedColormap
from matplotlib.patches import Rectangle, Polygon as MPoly, FancyArrow
import matplotlib.patheffects as pe

for f in fm.findSystemFonts():
    if "/inter/" in f.lower():
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"

import os
D, O = "data", os.environ.get("OUTDIR", "out")
DPI = int(os.environ.get("DPI", "150")); PDF = os.environ.get("PDF") == "1"
ALB = "ESRI:102022"  # Africa Albers Equal Area Conic
INK, MUTED, RULE = "#1f2328", "#5b6168", "#c9ccd1"
OUTSIDE, NIG_OTHER, PAPER = "#f3f2ee", "#e4e1d9", "#ffffff"
halo = [pe.withStroke(linewidth=2.6, foreground="white")]

states = gpd.read_file(f"{D}/trend_by_state.shp").to_crs(ALB)
lgas = gpd.read_file(f"{D}/trend_by_lga.shp").to_crs(ALB)
nigeria = gpd.read_file(f"{D}/nigeria_states_context.shp").to_crs(ALB)
nig_outline = gpd.GeoDataFrame(geometry=[nigeria.buffer(1500).unary_union.buffer(-1500)], crs=ALB)

xmin, ymin, xmax, ymax = states.total_bounds
padx, pady = (xmax - xmin) * 0.035, (ymax - ymin) * 0.08
EXT = [xmin - padx, xmax + padx, ymin - pady, ymax + pady]


def warp(path, nearest=False, res=400):
    with rasterio.open(path) as src:
        tr, w, h = calculate_default_transform(src.crs, ALB, src.width, src.height, *src.bounds, resolution=res)
        dst = np.full((h, w), np.nan, dtype="float32")
        reproject(rasterio.band(src, 1), dst, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=tr, dst_crs=ALB, src_nodata=src.nodata, dst_nodata=np.nan,
                  resampling=Resampling.nearest if nearest else Resampling.bilinear)
        l, t = tr.c, tr.f
        return dst, [l, l + w * tr.a, t + h * tr.e, t]


def north_arrow(fig, x, y, s=0.022):
    ax = fig.add_axes([x, y, s, s * 2.1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 2.1)
    ax.add_patch(MPoly([[0.5, 1.75], [0.18, 0.55], [0.5, 0.8]], closed=True, fc=INK, ec=INK, lw=0.8))
    ax.add_patch(MPoly([[0.5, 1.75], [0.82, 0.55], [0.5, 0.8]], closed=True, fc="white", ec=INK, lw=0.8))
    ax.text(0.5, 1.82, "N", ha="center", va="bottom", fontsize=10, fontweight="bold", color=INK)


def scale_bar(ax, km=(0, 50, 100, 200)):
    x0 = EXT[1] - (EXT[1] - EXT[0]) * 0.215
    y0 = EXT[2] + (EXT[3] - EXT[2]) * 0.06
    h = (EXT[3] - EXT[2]) * 0.011
    for i in range(len(km) - 1):
        ax.add_patch(Rectangle((x0 + km[i] * 1000, y0), (km[i + 1] - km[i]) * 1000, h,
                               fc=INK if i % 2 == 0 else "white", ec=INK, lw=0.7, zorder=20))
    for k in km:
        ax.text(x0 + k * 1000, y0 + h * 1.9, f"{k}", ha="center", va="bottom", fontsize=7, color=INK, zorder=20)
    ax.text(x0 + km[-1] * 1000 + 9000, y0 + h / 2, "km", va="center", fontsize=7, color=INK, zorder=20)


from pyproj import Transformer
_inv = Transformer.from_crs(ALB, 4326, always_xy=True)


def graticule_ticks(ax, lons=(4, 6, 8, 10, 12, 14), lats=(10, 11, 12, 13)):
    """Tick marks on all four sides where meridians/parallels cross the frame; labels left and bottom."""
    ax.apply_aspect()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    t = np.linspace(0, 1, 4000)
    tk = dict(color=INK, lw=0.8, clip_on=False, zorder=30)
    for side, xs, ys in [("bottom", x0 + t * (x1 - x0), np.full_like(t, y0)), ("top", x0 + t * (x1 - x0), np.full_like(t, y1))]:
        lo, _ = _inv.transform(xs, ys)
        for L in lons:
            i = np.where(np.diff(np.sign(lo - L)) != 0)[0]
            if not len(i):
                continue
            x = np.interp(L, lo[i[0]:i[0] + 2], xs[i[0]:i[0] + 2])
            yy = y0 if side == "bottom" else y1
            d = (y1 - y0) * 0.012 * (-1 if side == "bottom" else 1)
            ax.plot([x, x], [yy, yy + d], **tk)
            ax.text(x, yy + d * 1.6, f"{L}°E", ha="center", va="top" if side == "bottom" else "bottom",
                    fontsize=8.5, color=MUTED, clip_on=False)
    for side, xs, ys in [("left", np.full_like(t, x0), y0 + t * (y1 - y0)), ("right", np.full_like(t, x1), y0 + t * (y1 - y0))]:
        _, la = _inv.transform(xs, ys)
        for L in lats:
            i = np.where(np.diff(np.sign(la - L)) != 0)[0]
            if not len(i):
                continue
            y = np.interp(L, la[i[0]:i[0] + 2], ys[i[0]:i[0] + 2])
            xx = x0 if side == "left" else x1
            d = (x1 - x0) * 0.005 * (-1 if side == "left" else 1)
            ax.plot([xx, xx + d], [y, y], **tk)
            ax.text(xx + d * 1.6, y, f"{L}°N", ha="right" if side == "left" else "left", va="center",
                    fontsize=8.5, color=MUTED, clip_on=False)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)


def base(ax):
    ax.set_facecolor(OUTSIDE)
    nig_outline.plot(ax=ax, color=NIG_OTHER, zorder=1); nigeria.boundary.plot(ax=ax, color="white", linewidth=0.6, zorder=1.5)
    for name, lon, lat in [("NIGER", 8.5, 13.75), ("CHAD", 14.35, 13.2), ("CAMEROON", 13.9, 9.85),
                           ("BENIN", 3.05, 11.4)]:
        p = gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(ALB).iloc[0]
        ax.text(p.x, p.y, name, fontsize=8, color="#9a978f", ha="center", va="center",
                fontweight="medium", zorder=2, alpha=0.9)


def overlay(ax, label=True, lga=False):
    if lga:
        lgas.boundary.plot(ax=ax, color="white", linewidth=0.25, alpha=0.6, zorder=6)
    states.boundary.plot(ax=ax, color="#2b2b2b", linewidth=0.8, zorder=7)
    nig_outline.boundary.plot(ax=ax, color="#2b2b2b", linewidth=1.3, zorder=7)
    if label:
        for _, r in states.iterrows():
            c = r.geometry.representative_point()
            ax.text(c.x, c.y, r.ADM1_NAME.upper(), fontsize=8.2, fontweight="semibold", color=INK,
                    ha="center", va="center", path_effects=halo, zorder=9)


def layout(num, title, subtitle, draw, legend, findings, notes, fname, middle=None):
    fig = plt.figure(figsize=(16.54, 11.69), dpi=150, facecolor=PAPER)  # A3 landscape
    fig.text(0.03, 0.945, title, fontsize=24, fontweight="bold", color=INK, va="center")
    fig.text(0.03, 0.905, subtitle, fontsize=12.5, color=MUTED, va="center")
    fig.add_artist(plt.Line2D([0.03, 0.97], [0.882, 0.882], color=INK, lw=1.4))

    ax = fig.add_axes([0.05, 0.315, 0.895, 0.53])
    base(ax); draw(ax)
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_color(INK); s.set_linewidth(0.9)
    scale_bar(ax); north_arrow(fig, 0.912, 0.335); graticule_ticks(ax)

    # bottom band
    fig.add_artist(plt.Line2D([0.03, 0.97], [0.272, 0.272], color=RULE, lw=0.8))
    lax = fig.add_axes([0.03, 0.05, 0.29, 0.21]); lax.axis("off"); legend(lax)
    if middle is None:
        fax = fig.add_axes([0.345, 0.05, 0.33, 0.21]); fax.axis("off")
        fax.text(0, 0.98, "KEY FINDINGS", fontsize=9, fontweight="bold", color=MUTED, va="top")
        y = 0.83
        for line in findings:
            fax.text(0, y, "▪", fontsize=9, color=INK, va="top")
            fax.text(0.03, y, line, fontsize=10, color=INK, va="top", linespacing=1.35, wrap=True)
            y -= 0.125 * (line.count("\n") + 1) + 0.06
    else:
        middle(fig)
    # inset locator
    iax = fig.add_axes([0.70, 0.065, 0.12, 0.19])
    nig_outline.plot(ax=iax, color="#e4e1d9")
    states.plot(ax=iax, color="#4d7c5a", edgecolor="white", linewidth=0.3)
    nig_outline.boundary.plot(ax=iax, color=INK, linewidth=0.7)
    iax.set_xticks([]); iax.set_yticks([]); iax.set_aspect("equal"); iax.set_xlabel(""); iax.set_ylabel("")
    for s in iax.spines.values():
        s.set_color(RULE)
    fig.text(0.76, 0.262, "LOCATION IN NIGERIA", fontsize=8, fontweight="bold", color=MUTED, ha="center")
    # credits
    cax = fig.add_axes([0.84, 0.05, 0.13, 0.21]); cax.axis("off")
    cax.text(0, 0.98, "DATA & METHOD", fontsize=8, fontweight="bold", color=MUTED, va="top")
    cax.text(0, 0.86, notes, fontsize=7.3, color=INK, va="top", linespacing=1.45, wrap=True)
    cax.text(0, 0.04, "Map: Progress Peter Akpan  ·  February 2026\nProjection: Africa Albers Equal Area Conic",
             fontsize=7, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(f"{O}/{fname}", dpi=DPI, facecolor=PAPER)
    if PDF:
        fig.savefig(f"{O}/{fname[:-4]}.pdf", facecolor=PAPER)
    plt.close(fig)
    print("saved", fname)


NOTES = ("MODIS MOD13Q1 v061 NDVI, 250 m,\nJul–Oct means 2001–2025 (QA ≤ 1).\n"
         "Trend: Sen's slope × 10 (per decade).\nSignificance: Mann-Kendall, p < 0.05.\n"
         "Pixels need ≥ 20 of 25 valid years.\nBoundaries: FAO GAUL 2015.")


def class_legend(lax, title, colors, labels, ncol=1):
    lax.text(0, 0.98, title, fontsize=9, fontweight="bold", color=MUTED, va="top")
    n = len(colors); per = int(np.ceil(n / ncol))
    for i, (c, l) in enumerate(zip(colors, labels)):
        col, row = divmod(i, per)
        x, y = col * 0.5, 0.80 - row * 0.115
        lax.add_patch(Rectangle((x, y - 0.075), 0.07, 0.085, fc=c, ec="#8a8a8a", lw=0.5, transform=lax.transAxes))
        lax.text(x + 0.09, y - 0.032, l, fontsize=9.5, color=INK, va="center", transform=lax.transAxes)


# ---------- Map 1: Sen's slope ----------
SL_BREAKS = [-1, -0.04, -0.02, -0.01, 0.01, 0.02, 0.04, 1]
SL_COLS = ["#8c510a", "#d8b365", "#f1dfb6", "#f4f2ea", "#c7eae5", "#5ab4ac", "#01665e"]
SL_LABS = ["< −0.04  strong browning", "−0.04 to −0.02", "−0.02 to −0.01", "−0.01 to +0.01  stable",
           "+0.01 to +0.02", "+0.02 to +0.04", "> +0.04  strong greening"]
sl_cmap, sl_norm = ListedColormap(SL_COLS), BoundaryNorm(SL_BREAKS, 7)
slope, sl_ext = warp(f"{D}/preview_1km_ndvi_slope_per_decade.tif", res=300)
slope[slope < -9000] = np.nan

layout(1, "Is the Sahel greening or browning?",
       "Change in growing-season greenness (NDVI) per decade, northern Nigeria, 2001–2025",
       lambda ax: (ax.imshow(slope, extent=sl_ext, cmap=sl_cmap, norm=sl_norm, zorder=4, interpolation="nearest"),
                   overlay(ax)),
       lambda lax: class_legend(lax, "NDVI CHANGE PER DECADE (SEN'S SLOPE)", SL_COLS, SL_LABS),
       ["Across the 10 states, greenness rose by an average\nof +0.012 NDVI per decade.",
        "Borno (+0.030), Katsina (+0.030) and Zamfara (+0.029)\ngreened fastest.",
        "Gombe (−0.020), Kebbi (−0.015) and Bauchi (−0.009)\nare the only states with a net decline."],
       NOTES, "G1-3_Map1_NDVI_trend_per_decade.png")

# ---------- Map 2: significance classes ----------
cls, cl_ext = warp(f"{D}/trend_class.tif", nearest=True, res=400)
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
_m = geometry_mask(states.geometry, cls.shape, from_bounds(cl_ext[0], cl_ext[2], cl_ext[1], cl_ext[3], cls.shape[1], cls.shape[0]))
cls[_m] = np.nan  # GEE wrote masked pixels as 0; clip to the 10 states
CL_COLS = ["#a6611a", "#e9e5da", "#1a9641"]
cl_cmap, cl_norm = ListedColormap(CL_COLS), BoundaryNorm([-1.5, -0.5, 0.5, 1.5], 3)
layout(2, "Where the change is statistically real",
       "Pixels with a significant NDVI trend (Mann-Kendall p < 0.05), 2001–2025",
       lambda ax: (ax.imshow(cls, extent=cl_ext, cmap=cl_cmap, norm=cl_norm, zorder=4, interpolation="nearest"),
                   overlay(ax)),
       lambda lax: class_legend(lax, "TREND CLASS", CL_COLS[::-1],
                                ["Significant greening  (38.2% of area)", "No significant trend",
                                 "Significant browning  (16.4% of area)"]),
       ["38.2% of the study area greened significantly;\n16.4% browned significantly.",
        "Katsina has the largest greening share (64.9%),\nwith only 2.9% browning.",
        "Browning clusters in the south: Kebbi (39.6%),\nGombe (39.3%) and Bauchi (33.7%)."],
       NOTES, "G1-3_Map2_significant_trend_class.png")

# ---------- Map 3: mean NDVI ----------
mean, mn_ext = warp(f"{D}/preview_1km_ndvi_mean_2001_2025.tif", res=300)
mean[mean < -9000] = np.nan
MN_COLS = ["#c8a46a", "#dcc98e", "#e8e3a2", "#b9d98a", "#78bf6a", "#35944a", "#0d6a33"]
mn_cmap = LinearSegmentedColormap.from_list("ndvi", MN_COLS)


def mean_legend(lax):
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.text(0, 0.98, "MEAN JUL–OCT NDVI, 2001–2025", fontsize=9, fontweight="bold", color=MUTED, va="top")
    g = np.linspace(0, 1, 256)[None, :]
    lax.imshow(g, extent=[0, 0.9, 0.55, 0.70], aspect="auto", cmap=mn_cmap, transform=lax.transAxes)
    lax.add_patch(Rectangle((0, 0.55), 0.9, 0.15, fill=False, ec="#8a8a8a", lw=0.5, transform=lax.transAxes))
    for v, x in [(0.1, 0), (0.3, 0.3), (0.5, 0.6), (0.7, 0.9)]:
        lax.text(x, 0.47, f"{v:.1f}", ha="center", va="top", fontsize=9.5, color=INK, transform=lax.transAxes)
    lax.text(0, 0.30, "Sparse / bare", fontsize=9, color=MUTED, transform=lax.transAxes)
    lax.text(0.9, 0.30, "Dense vegetation", fontsize=9, color=MUTED, ha="right", transform=lax.transAxes)


layout(3, "The baseline: how green is the north in the rains?",
       "Long-term mean growing-season NDVI (July–October), 2001–2025",
       lambda ax: (ax.imshow(mean, extent=mn_ext, cmap=mn_cmap, vmin=0.1, vmax=0.7, zorder=4), overlay(ax)),
       mean_legend,
       ["Average July–October NDVI across the study\narea is 0.50.",
        "Greenness falls from the Guinea savanna in the\nsouth towards the Sahel edge in the far north.",
        "Read the trend maps against this baseline: a +0.03\nchange matters more where NDVI is low."],
       NOTES, "G1-3_Map3_mean_NDVI_baseline.png")

# ---------- Map 4: state scorecard ----------
st = states.copy()


def draw_states(ax):
    st.plot(ax=ax, column="slope_dec", cmap=sl_cmap, norm=sl_norm, edgecolor="#2b2b2b", linewidth=0.8, zorder=4)
    nig_outline.boundary.plot(ax=ax, color="#2b2b2b", linewidth=1.3, zorder=7)
    for _, r in st.iterrows():
        c = r.geometry.representative_point()
        ax.text(c.x, c.y + 14000, r.ADM1_NAME.upper(), fontsize=9, fontweight="bold", color=INK,
                ha="center", va="bottom", path_effects=halo, zorder=9)
        ax.text(c.x, c.y + 6000, f"{r.slope_dec:+.3f} / decade", fontsize=8, color=INK, ha="center",
                va="top", path_effects=halo, zorder=9)


def state_chart(fig):
    ax = fig.add_axes([0.445, 0.065, 0.23, 0.175])
    d = st.sort_values("pct_green")
    y = np.arange(len(d))
    ax.barh(y, d.pct_green, color="#1a9641", height=0.62, label="% significantly greening")
    ax.barh(y, -d.pct_brown, color="#a6611a", height=0.62, label="% significantly browning")
    ax.set_yticks(y); ax.set_yticklabels(d.ADM1_NAME, fontsize=8.5, color=INK)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-50, 75); ax.set_xticks([-40, -20, 0, 20, 40, 60])
    ax.set_xticklabels(["40%", "20%", "0", "20%", "40%", "60%"], fontsize=8, color=MUTED)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(RULE); ax.tick_params(length=0)
    ax.grid(axis="x", color="#eceae4", lw=0.6); ax.set_axisbelow(True)
    fig.text(0.345, 0.262, "SHARE OF STATE AREA WITH A SIGNIFICANT TREND", fontsize=9, fontweight="bold", color=MUTED)
    for i, (c, t) in enumerate([("#1a9641", "Greening"), ("#a6611a", "Browning")]):
        fig.add_artist(Rectangle((0.345 + i * 0.07, 0.236), 0.009, 0.012, fc=c, ec="none", transform=fig.transFigure))
        fig.text(0.358 + i * 0.07, 0.242, t, color=INK, fontsize=9, va="center")


layout(4, "State scorecard: who is greening, who is browning?",
       "Mean NDVI change per decade and share of each state with a significant trend, 2001–2025",
       draw_states,
       lambda lax: class_legend(lax, "MEAN NDVI CHANGE PER DECADE", SL_COLS, SL_LABS),
       None, NOTES, "G1-3_Map4_state_scorecard.png", middle=state_chart)

# ---------- Map 5: LGA net balance ----------
lg = lgas.copy()
lg["net"] = lg.pct_green - lg.pct_brown
NET_BREAKS = [-101, -40, -20, -5, 5, 20, 40, 101]
NET_LABS = ["< −40 pts  mostly browning", "−40 to −20", "−20 to −5", "−5 to +5  balanced",
            "+5 to +20", "+20 to +40", "> +40 pts  mostly greening"]
net_norm = BoundaryNorm(NET_BREAKS, 7)


def draw_lga(ax):
    lg.plot(ax=ax, column="net", cmap=sl_cmap, norm=net_norm, edgecolor="white", linewidth=0.25, zorder=4)
    overlay(ax, label=True)


top_g = lg.nlargest(5, "net"); top_b = lg.nsmallest(5, "net")


def lga_lists(fig):
    fig.text(0.345, 0.262, "MOST GREENING LGAs (net pts)", fontsize=9, fontweight="bold", color="#1a7a3c")
    fig.text(0.515, 0.262, "MOST BROWNING LGAs (net pts)", fontsize=9, fontweight="bold", color="#8c510a")
    for i, (_, r) in enumerate(top_g.iterrows()):
        fig.text(0.345, 0.232 - i * 0.033, f"{i+1}. {r.ADM2_NAME} ({r.ADM1_NAME})", fontsize=9.5, color=INK)
        fig.text(0.495, 0.232 - i * 0.033, f"+{r.net:.0f}", fontsize=9.5, color=INK, ha="right")
    for i, (_, r) in enumerate(top_b.iterrows()):
        fig.text(0.515, 0.232 - i * 0.033, f"{i+1}. {r.ADM2_NAME} ({r.ADM1_NAME})", fontsize=9.5, color=INK)
        fig.text(0.675, 0.232 - i * 0.033, f"{r.net:.0f}", fontsize=9.5, color=INK, ha="right")
    fig.text(0.345, 0.06, "Net balance = % of LGA area significantly greening − % significantly browning.",
             fontsize=8.5, color=MUTED)


layout(5, "Local hotspots: the greening balance by LGA",
       "Net share of each Local Government Area with significant greening minus browning, 2001–2025",
       draw_lga,
       lambda lax: class_legend(lax, "NET GREENING BALANCE (PERCENTAGE POINTS)", SL_COLS, NET_LABS),
       None, NOTES, "G1-3_Map5_LGA_greening_balance.png", middle=lga_lists)
print(top_g[["ADM2_NAME", "ADM1_NAME", "net"]]); print(top_b[["ADM2_NAME", "ADM1_NAME", "net"]])
