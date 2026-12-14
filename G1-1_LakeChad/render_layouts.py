"""
render_layouts.py  ·  G1-1 Lake Chad's Shrinking Shoreline

Draws the four published A4-landscape layouts (300 dpi PNG) with Python instead of ArcGIS Pro:
  1 Water occurrence 1984-2021      2 Transition classes
  3 Shoreline by year (generalised)  4 Water frequency 2025

Inputs (all from Google Drive, produced by the Earth Engine scripts in this folder), placed in DATA_DIR:
  occurrence.tif          <- LakeChad_occurrence.tif          (MapGallery_01_LakeChad.js)
  transition.tif          <- LakeChad_transition.tif          (MapGallery_01_LakeChad.js)
  epochs30_*.tif          <- LakeChad_final_epochs_30m-*.tif   (MapGallery_01_LakeChad_LayoutInputs.js, 4 tiles)
  freq30_*.tif            <- LakeChad_final_freq2025_30m-*.tif (MapGallery_01_LakeChad_LayoutInputs.js, 4 tiles)
  rgb.tif                 <- LakeChad_preview_rgb2025_150m.tif (MapGallery_01_LakeChad_LayoutInputs.js; optional backdrop)
  borders.geojson         <- LakeChad_preview_borders.geojson  (MapGallery_01_LakeChad_LayoutInputs.js; optional)

Usage:  python render_layouts.py [DATA_DIR] [OUT_DIR] [map numbers...]
        python render_layouts.py data out 1 2 3 4
Needs:  numpy, scipy, rasterio, pyproj, matplotlib (about 3 GB RAM for the 30 m shoreline generalisation).
"""
import json, os, sys
import numpy as np
import rasterio
from rasterio.enums import Resampling
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm, LinearSegmentedColormap
from matplotlib.patches import Patch, Rectangle, FancyArrow
from matplotlib.lines import Line2D
from pyproj import Transformer

D = sys.argv[1] if len(sys.argv) > 1 else "data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
os.makedirs(OUT, exist_ok=True)
DPI = 300
W, H = 11.69, 8.27
TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32633", always_xy=True)

CREDITS = ("Data: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016); USGS Landsat 8/9 Collection 2 Level-2. "
           "Projection: WGS 1984 UTM Zone 33N (EPSG:32633).\n"
           "Map: Progress Peter Akpan | December 2025")

TOWNS = [("Bol", 14.71, 13.46), ("Baga Sola", 14.32, 13.53), ("Bosso", 13.31, 13.70),
         ("N'Guigmi", 13.11, 14.25), ("Kukawa", 13.56, 12.93), ("Monguno", 13.61, 12.67),
         ("Ngouboua", 14.02, 13.42), ("Doro Gowon", 14.07, 13.10)]


def read(path, max_w=3600, band=None):
    with rasterio.open(path) as src:
        f = max(1, src.width // max_w)
        shape = (src.height // f, src.width // f)
        if band is None:
            arr = src.read(out_shape=(src.count,) + shape, resampling=Resampling.nearest)
        else:
            arr = src.read(band, out_shape=shape, resampling=Resampling.nearest)
        b = src.bounds
    return arr, (b.left, b.right, b.bottom, b.top)


def read_full(prefix, band=None):
    """Mosaic all GEE tiles for a prefix at full 30 m resolution."""
    import glob
    from rasterio.merge import merge
    files = sorted(glob.glob(os.path.join(D, prefix + "*.tif")))
    srcs = [rasterio.open(f) for f in files]
    arr, tr = merge(srcs, indexes=[band] if band else None)
    h, w = arr.shape[1:]
    ext = (tr.c, tr.c + tr.a * w, tr.f + tr.e * h, tr.f)
    for s_ in srcs:
        s_.close()
    return arr, ext


def generalise(mask, px_m, agg_m=2000, min_km2=5.0):
    """Aggregate-Polygons-style generalisation on a 30 m mask: close gaps < agg_m, drop parts/holes < min_km2."""
    from scipy import ndimage as ndi
    r = agg_m / 2.0 / px_m
    dil = ndi.distance_transform_edt(~mask) <= r
    closed = ndi.distance_transform_edt(dil) > r
    closed |= mask
    min_px = int(min_km2 * 1e6 / (px_m * px_m))
    lab, n = ndi.label(closed)
    sizes = np.bincount(lab.ravel())
    keep_ids = np.where(sizes >= min_px)[0]; keep_ids = keep_ids[keep_ids > 0]
    keep = np.isin(lab, keep_ids)
    holes = ndi.binary_fill_holes(keep) & ~keep
    hl, hn = ndi.label(holes)
    hs = np.bincount(hl.ravel())
    small = np.where(hs < min_px)[0]; small = small[small > 0]
    keep |= np.isin(hl, small)
    return keep


def base_figure(title, subtitle):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor("white")
    fig.text(0.35 / W, 7.95 / H, title, fontsize=22, fontweight="bold", color="#1b2a3a", va="center")
    fig.text(0.35 / W, 7.62 / H, subtitle, fontsize=12, color="#3c4a57", va="center")
    ax = fig.add_axes([0.42 / W, 0.95 / H, 8.13 / W, 6.22 / H])
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#444"); s.set_linewidth(0.8)
    fig.text(0.35 / W, 0.42 / H, CREDITS, fontsize=6.3, color="#555", va="center", linespacing=1.5)
    # thin neat-line around page content
    fig.add_artist(Rectangle((0.15 / W, 0.15 / H), (W - 0.3) / W, (H - 0.3) / H, transform=fig.transFigure,
                             fill=False, lw=0.6, ec="#999"))
    return fig, ax


def backdrop(ax, extent):
    rgbp = os.path.join(D, "rgb.tif")
    if os.path.exists(rgbp):
        arr, ext = read(rgbp)
        img = np.moveaxis(arr[:3], 0, -1)
        alpha = (img.sum(axis=2) > 0).astype(np.uint8) * 255
        ax.set_facecolor("#d9c4a0")
        ax.imshow(np.dstack([img, alpha]), extent=ext, interpolation="bilinear", zorder=0)
    else:
        ax.set_facecolor("#ece6d6")
    ax.set_xlim(extent[0], extent[1]); ax.set_ylim(extent[2], extent[3])
    ax.set_aspect("equal")


def context(ax, extent, light=False):
    bp = os.path.join(D, "borders.geojson")
    col = "#c0392b" if not light else "#7a7a7a"
    if os.path.exists(bp):
        gj = json.load(open(bp))
        for f in gj["features"]:
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]] if g["type"] == "Polygon" else []
            for poly in polys:
                for ring in poly:
                    xs, ys = TO_UTM.transform([p[0] for p in ring], [p[1] for p in ring])
                    ax.plot(xs, ys, color=col, lw=1.1, zorder=5, alpha=0.9)
    labels = [("NIGER", 13.15, 14.45), ("CHAD", 15.35, 13.75), ("NIGERIA", 13.15, 12.45), ("CAMEROON", 14.55, 12.32)]
    for name, lon, lat in labels:
        x, y = TO_UTM.transform(lon, lat)
        ax.text(x, y, name, fontsize=10, fontweight="bold", color="white" if not light else "#555",
                ha="center", va="center", zorder=7, alpha=0.95,
                path_effects=[__import__("matplotlib.patheffects", fromlist=["x"]).withStroke(linewidth=2.2, foreground="#333" if not light else "white")])
    pe = __import__("matplotlib.patheffects", fromlist=["x"])
    for name, lon, lat in TOWNS:
        x, y = TO_UTM.transform(lon, lat)
        ax.plot(x, y, "o", ms=3.2, mfc="white", mec="#222", mew=0.8, zorder=8)
        ax.text(x + 2500, y + 2500, name, fontsize=7.5, color="#111", zorder=8,
                path_effects=[pe.withStroke(linewidth=2, foreground="white")])
    ax.set_xlim(extent[0], extent[1]); ax.set_ylim(extent[2], extent[3])


TO_GEO = Transformer.from_crs("EPSG:32633", "EPSG:4326", always_xy=True)


def _dms(v, pos, neg):
    hemi = pos if v >= 0 else neg
    v = abs(v)
    d = int(v)
    m = int(round((v - d) * 60))
    return "{}\u00b0{:02d}\u2032{}".format(d, m, hemi)


def edge_coords(ax, extent, lons=(13.0, 13.5, 14.0, 14.5, 15.0, 15.5), lats=(12.5, 13.0, 13.5, 14.0, 14.5)):
    """Geographic coordinate ticks and labels on all four edges of the map frame."""
    xmin, xmax, ymin, ymax = extent
    tick = 0.012 * (ymax - ymin)
    kw = dict(fontsize=7, color="#222", clip_on=False, zorder=12)
    xs = np.linspace(xmin, xmax, 3000)
    for y_edge, inward, va, off in ((ymin, 1, "top", -0.012), (ymax, -1, "bottom", 0.010)):
        lon, _ = TO_GEO.transform(xs, np.full_like(xs, y_edge))
        for L in lons:
            if lon.min() < L < lon.max():
                x = float(np.interp(L, lon, xs))
                ax.plot([x, x], [y_edge, y_edge + inward * tick], color="#222", lw=0.8, clip_on=False, zorder=12)
                ax.text(x, y_edge + off * (ymax - ymin), _dms(L, "E", "W"), ha="center", va=va, **kw)
    ys = np.linspace(ymin, ymax, 3000)
    for x_edge, inward, ha, off, rot in ((xmin, 1, "right", -0.008, 90), (xmax, -1, "left", 0.008, 270)):
        _, lat = TO_GEO.transform(np.full_like(ys, x_edge), ys)
        for L in lats:
            if lat.min() < L < lat.max():
                y = float(np.interp(L, lat, ys))
                ax.plot([x_edge, x_edge + inward * tick], [y, y], color="#222", lw=0.8, clip_on=False, zorder=12)
                ax.text(x_edge + off * (xmax - xmin), y, _dms(L, "N", "S"), ha=ha, va="center", rotation=rot,
                        rotation_mode="anchor" if False else "default", **kw)
    ax.set_xlim(xmin, xmax); ax.set_ylim(ymin, ymax)


def scalebar(ax, extent):
    x0 = extent[0] + 0.04 * (extent[1] - extent[0])
    y0 = extent[2] + 0.05 * (extent[3] - extent[2])
    seg = 25000
    ax.add_patch(Rectangle((x0 - 6000, y0 - 9000), 4 * seg + 22000, 21000, fc="white", ec="none", alpha=0.85, zorder=9))
    for i in range(4):
        ax.add_patch(Rectangle((x0 + i * seg, y0), seg, 3000, fc="#222" if i % 2 == 0 else "white", ec="#222", lw=0.6, zorder=10))
    for i, v in enumerate([0, 25, 50, 75, 100]):
        ax.text(x0 + i * seg, y0 + 4500, str(v), fontsize=6.5, ha="center", zorder=10)
    ax.text(x0 + 4 * seg + 5000, y0 + 1500, "km", fontsize=6.5, va="center", zorder=10)


def north_arrow(fig):
    x, y = 10.7 / W, 1.35 / H
    fig.patches.append(FancyArrow(x, y, 0, 0.055, width=0.006, head_width=0.022, head_length=0.03,
                                  transform=fig.transFigure, color="#222"))
    fig.text(x, y + 0.095, "N", ha="center", fontsize=13, fontweight="bold", color="#222")


def legend(fig, title, handles, labels, note=None, ncol=1):
    lax = fig.add_axes([8.75 / W, 2.2 / H, 2.75 / W, 5.15 / H]); lax.axis("off")
    lax.text(0, 1, "Legend", fontsize=12, fontweight="bold", va="top", transform=lax.transAxes)
    lax.text(0, 0.93, title, fontsize=9, fontweight="bold", va="top", transform=lax.transAxes, color="#333")
    lg = lax.legend(handles, labels, loc="upper left", bbox_to_anchor=(0, 0.87), frameon=False, fontsize=8.3,
                    handlelength=1.6, handleheight=1.1, labelspacing=0.55, ncol=ncol)
    if note:
        fig.text(8.75 / W, 3.4 / H, note, fontsize=7.3, color="#444", va="top", linespacing=1.4)
    return lax


def colorbar_legend(fig, title, cmap, lo_label, hi_label):
    lax = fig.add_axes([8.75 / W, 2.2 / H, 2.75 / W, 5.15 / H]); lax.axis("off")
    lax.text(0, 1, "Legend", fontsize=12, fontweight="bold", va="top", transform=lax.transAxes)
    lax.text(0, 0.93, title, fontsize=9, fontweight="bold", va="top", transform=lax.transAxes, color="#333")
    cax = fig.add_axes([8.8 / W, 4.2 / H, 0.32 / W, 2.6 / H])
    grad = np.linspace(1, 0, 256)[:, None]
    cax.imshow(grad, aspect="auto", cmap=cmap); cax.set_xticks([]); cax.set_yticks([])
    fig.text(9.2 / W, 6.75 / H, hi_label, fontsize=8.3, va="center")
    fig.text(9.2 / W, 4.25 / H, lo_label, fontsize=8.3, va="center")
    fig.text(8.8 / W, 3.85 / H, "Clear = never water", fontsize=7.6, color="#444")


def save(fig, name):
    p = os.path.join(OUT, name + ".png")
    fig.savefig(p, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("saved", p)


# ---------------------------------------------------------------- Map 1
def map1():
    arr, ext = read(os.path.join(D, "occurrence.tif"), band=1)
    fig, ax = base_figure("Lake Chad: How Often Is There Water?",
                          "Share of months with surface water, 1984–2021 (JRC Global Surface Water)")
    backdrop(ax, ext)
    cmap = LinearSegmentedColormap.from_list("ylgnbu", ["#ffffcc", "#a1dab4", "#41b6c4", "#2c7fb8", "#253494"])
    m = np.ma.masked_equal(arr, 0)
    ax.imshow(m, extent=ext, cmap=cmap, vmin=1, vmax=100, interpolation="nearest", zorder=2)
    context(ax, ext); scalebar(ax, ext); edge_coords(ax, ext); north_arrow(fig)
    colorbar_legend(fig, "Water occurrence 1984–2021 (%)", cmap, "Rarely (1 %)", "Always (100 %)")
    save(fig, "MG01_Map1_Occurrence")


# ---------------------------------------------------------------- Map 2
JRC = [(1, "Permanent", "#0000ff"), (2, "New permanent", "#22b14c"), (3, "Lost permanent", "#d1102d"),
       (4, "Seasonal", "#99d9ea"), (5, "New seasonal", "#b5e61d"), (6, "Lost seasonal", "#e6a1aa"),
       (7, "Seasonal to permanent", "#ff7f27"), (8, "Permanent to seasonal", "#ffc90e"),
       (9, "Ephemeral permanent", "#7f7f7f"), (10, "Ephemeral seasonal", "#c3c3c3")]


def map2():
    arr, ext = read(os.path.join(D, "transition.tif"), band=1)
    fig, ax = base_figure("Lake Chad: Where Water Was Gained and Lost",
                          "Surface water transition classes, first year vs last year, 1984–2021")
    ax.set_facecolor("#e8e8e8")
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect("equal")
    cmap = ListedColormap([c for _, _, c in JRC])
    norm = BoundaryNorm(np.arange(0.5, 11.5, 1), cmap.N)
    ax.imshow(np.ma.masked_equal(arr, 0), extent=ext, cmap=cmap, norm=norm, interpolation="nearest", zorder=2)
    context(ax, ext, light=True); scalebar(ax, ext); edge_coords(ax, ext); north_arrow(fig)
    present = set(np.unique(arr).tolist())
    rows = [r for r in JRC if r[0] in present]
    legend(fig, "Surface water transition 1984–2021",
           [Patch(fc=c, ec="#555", lw=0.4) for _, _, c in rows], [l for _, l, _ in rows])
    save(fig, "MG01_Map2_Transition")
    return {r[1]: int((arr == r[0]).sum()) for r in JRC}


# ---------------------------------------------------------------- Map 3
EPOCHS = [("w1985", "1985 (JRC GSW)", "#08306b"), ("w2000", "2000 (JRC GSW)", "#2171b5"),
          ("w2010", "2010 (JRC GSW)", "#6baed6"), ("w2021", "2021 (JRC GSW)", "#9ecae1"),
          ("w2025", "2025 (Landsat MNDWI)", "#f16913")]


def map3():
    from scipy import ndimage as ndi
    import glob
    full = bool(glob.glob(os.path.join(D, "epochs30_*.tif")))
    if full:
        first, ext = read_full("epochs30_", band=1)
        h, w = first.shape[1:]; del first
    else:
        arr, ext = read(os.path.join(D, "epochs.tif"))
        h, w = arr.shape[1:]
    px_m = (ext[1] - ext[0]) / w
    print("Map 3 grid", w, "x", h, "at", round(px_m, 1), "m")
    fig, ax = base_figure("Lake Chad's Shifting Shoreline",
                          "Water extent in 1985, 2000, 2010, 2021 (JRC) and 2025 (Landsat 8/9)")
    backdrop(ax, ext)
    f = 3 if px_m < 60 else 1                      # contour on a 90 m grid of the 30 m result (smooth lines)
    order = [4, 3, 2, 1, 0]
    for i in order:
        _, label, col = EPOCHS[i]
        band = read_full("epochs30_", band=i + 1)[0][0] if full else arr[i]
        keep = generalise(band == 1, px_m); del band
        import gc; gc.collect()
        hh, ww = (h // f) * f, (w // f) * f
        frac = keep[:hh, :ww].reshape(hh // f, f, ww // f, f).mean(axis=(1, 3))
        sm = ndi.gaussian_filter(frac, 2.5)
        xs = np.linspace(ext[0], ext[0] + ww * px_m, ww // f); ys = np.linspace(ext[3], ext[3] - hh * px_m, hh // f)
        ax.contour(xs, ys, sm, levels=[0.5], colors=[col], linewidths=2.0 if i == 4 else 1.6, zorder=3 + (4 - order.index(i)))
        print("  ", label, "done")
    context(ax, ext); scalebar(ax, ext); edge_coords(ax, ext); north_arrow(fig)
    legend(fig, "Water extent by year (outline)", [Line2D([0], [0], color=c, lw=2.2) for _, _, c in EPOCHS],
           [l for _, l, _ in EPOCHS],
           note="1985 has large data gaps in the JRC record.\n2025 uses a different method (MNDWI\nfrequency \u2265 25 %) and may miss\nreed-covered water.\nShorelines generalised: gaps < 2 km\nmerged, parts < 5 km\u00b2 removed.")
    save(fig, "MG01_Map3_Shoreline")


# ---------------------------------------------------------------- Map 4
def map4():
    import glob
    if glob.glob(os.path.join(D, "freq30_*.tif")):
        arr, ext = read_full("freq30_"); arr = arr[0]
        print("Map 4 grid", arr.shape)
    else:
        arr, ext = read(os.path.join(D, "freq.tif"), band=1)
    fig, ax = base_figure("Lake Chad in 2025",
                          "Share of clear Landsat 8/9 observations classed as water (MNDWI > 0)")
    backdrop(ax, ext)
    cls = np.zeros_like(arr, dtype=np.uint8)
    cls[(arr >= 25) & (arr < 75)] = 1
    cls[(arr >= 75) & (arr <= 100)] = 2
    cmap = ListedColormap(["#7fcdbb", "#0c2c84"])
    if cls.shape[1] > 6000:                        # classified at 30 m; aggregate 3x3 blocks by majority for print
        f = 3
        hh, ww = (cls.shape[0] // f) * f, (cls.shape[1] // f) * f
        blk = cls[:hh, :ww].reshape(hh // f, f, ww // f, f)
        counts = np.stack([(blk == k).sum(axis=(1, 3)) for k in (0, 1, 2)])
        del blk
        cls = counts.argmax(axis=0).astype(np.uint8)
        ext = (ext[0], ext[0] + (ext[1] - ext[0]) * ww / arr.shape[1], ext[3] - (ext[3] - ext[2]) * hh / arr.shape[0], ext[3])
    ax.imshow(np.ma.masked_equal(cls, 0), extent=ext, cmap=cmap, vmin=1, vmax=2, interpolation="nearest", zorder=2)
    context(ax, ext); scalebar(ax, ext); edge_coords(ax, ext); north_arrow(fig)
    legend(fig, "Landsat 8/9 water frequency 2025",
           [Patch(fc="none", ec="#777", lw=0.6), Patch(fc="#7fcdbb", ec="#555", lw=0.4), Patch(fc="#0c2c84", ec="#555", lw=0.4)],
           ["Rarely wet (< 25 %)  – no colour", "Seasonal water (25–75 %)", "Permanent water (≥ 75 %)"],
           note="Method differs from JRC; MNDWI\nmay miss water under reeds and\nfloating vegetation.")
    save(fig, "MG01_Map4_Frequency2025")


if __name__ == "__main__":
    which = sys.argv[3:] or ["1", "2", "3", "4"]
    for k in which:
        r = {"1": map1, "2": map2, "3": map3, "4": map4}[k]()
        if r:
            print(r)
