"""Create Figure 1: cultural-origin geography and sample composition."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
import pandas as pd
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Circle, Rectangle

import plotting_utils as base


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "model"
GEOGRAPHY = ROOT / "data" / "geography"
DEFAULT_OUTDIR = ROOT / "outputs" / "figures"
SOURCE_OUTDIR = ROOT / "outputs" / "source_data"


REGION_ORDER = [
    "Anglo-American",
    "Continental European",
    "Asian",
    "Latin American",
    "African/Middle Eastern",
]

REGION_COLORS = {
    "Anglo-American": "#168C83",
    "Continental European": "#6250A3",
    "Asian": "#356FB6",
    "Latin American": "#D17A2B",
    "African/Middle Eastern": "#B84C3D",
}

REGION_LABELS = {
    "Anglo-American": "Anglophone core",
    "Continental European": "Continental Europe",
    "Asian": "Asia",
    "Latin American": "Latin America",
    "African/Middle Eastern": "Africa & Middle East",
}

SHORT_LABELS = {
    "Anglo-American": "Anglophone core",
    "Continental European": "Cont. Europe",
    "Asian": "Asia",
    "Latin American": "Latin America",
    "African/Middle Eastern": "Africa/Middle East",
}


def configure_style(bg: str) -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "figure.facecolor": bg,
            "savefig.facecolor": bg,
            "axes.facecolor": bg,
            "axes.linewidth": 0.45,
            "xtick.major.width": 0.45,
            "ytick.major.width": 0.45,
            "axes.unicode_minus": False,
        }
    )


def load_region_profile() -> pd.DataFrame:
    df = pd.read_csv(DATA / "recipe_level.csv.gz", compression="gzip").rename(
        columns={
            "cultural_origin_region": "macro_region",
            "household_acceptance_share": "Fam_strict",
        }
    )
    rev = pd.read_csv(DATA / "review_level.csv.gz", compression="gzip")
    review_counts = (
        rev.merge(df[["recipe_id", "macro_region"]], on="recipe_id", how="inner")
        .groupby("macro_region")
        .size()
        .rename("n_reviews")
    )
    profile = (
        df.groupby("macro_region")
        .agg(
            n_recipes=("recipe_id", "count"),
            sample_share=("recipe_id", lambda x: len(x) / len(df) * 100),
            mean_Fam_pct=("Fam_strict", lambda x: x.mean() * 100),
            se_Fam_pct=("Fam_strict", lambda x: x.std(ddof=1) / math.sqrt(len(x)) * 100),
        )
        .join(review_counts)
        .reindex(REGION_ORDER)
        .reset_index()
    )
    SOURCE_OUTDIR.mkdir(parents=True, exist_ok=True)
    profile.to_csv(SOURCE_OUTDIR / "Figure_1_region_profile.csv", index=False)
    return profile


def link_lw(share_pct: float) -> float:
    s_min, s_max = 2.7, 53.3
    scaled = (math.sqrt(share_pct) - math.sqrt(s_min)) / (math.sqrt(s_max) - math.sqrt(s_min))
    return 0.22 + 0.92 * scaled


def draw(outdir: Path, dpi: int = 600) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    bg = "#FFFFFF"
    land_neutral = "#E8E8E5"
    coast = "#FFFFFF"
    text = "#1F1F1D"
    subt = "#5F5C57"
    guide = "#D3D0C9"
    configure_style(bg)
    soft_halo = [pe.withStroke(linewidth=0.65, foreground=bg)]

    prof = load_region_profile()
    share = dict(zip(prof["macro_region"], prof["sample_share"]))
    entry = dict(zip(prof["macro_region"], prof["mean_Fam_pct"]))
    entry_se = dict(zip(prof["macro_region"], prof["se_Fam_pct"]))

    world_path = GEOGRAPHY / "world_countries.geojson"
    with world_path.open("r", encoding="utf-8") as handle:
        world = json.load(handle)

    all_x, all_y = [], []
    for feat in world["features"]:
        if (feat["properties"].get("CONTINENT") or "") == "Antarctica":
            continue
        for ring in base.geometry_to_rings(feat["geometry"]):
            x, y = base.equal_earth_project(ring[:, 0], ring[:, 1])
            all_x.extend(x.tolist())
            all_y.extend(y.tolist())

    fig = plt.figure(figsize=(7.72, 3.38), facecolor=bg)
    ax = fig.add_axes([0.018, 0.105, 0.675, 0.850])
    ax.set_facecolor(bg)

    for feat in world["features"]:
        props = feat["properties"]
        if (props.get("CONTINENT") or "") == "Antarctica":
            continue
        rings = base.geometry_to_rings(feat["geometry"])
        if not rings:
            continue
        region = base.classify_country(props)
        if region is None:
            patch = base.build_path_patch(
                rings, facecolor=land_neutral, edgecolor=coast, linewidth=0.045, zorder=1, alpha=0.94
            )
        else:
            patch = base.build_path_patch(
                rings,
                facecolor=REGION_COLORS[region],
                edgecolor=coast,
                linewidth=0.055,
                zorder=2,
                alpha=0.66,
            )
        ax.add_patch(patch)

    ax.set_xlim(min(all_x) - 0.015, max(all_x) + 0.015)
    ax.set_ylim(min(all_y) + 0.045, max(all_y) + 0.006)
    ax.set_aspect("equal")
    ax.axis("off")

    anchors_ll = {
        "Anglo-American": (-98, 38),
        "Continental European": (10, 50),
        "Latin American": (-72, -13),
        "Asian": (104, 32),
        "African/Middle Eastern": (41, 24),
    }
    center_ll = (-98, 38)
    cx_arr, cy_arr = base.equal_earth_project(np.array([center_ll[0]]), np.array([center_ll[1]]))
    cx, cy = float(cx_arr[0]), float(cy_arr[0])

    routes = {
        "Continental European": [center_ll, (-58, 61), (-22, 60), anchors_ll["Continental European"]],
        "Asian": [center_ll, (-25, 69), (62, 67), anchors_ll["Asian"]],
        "Latin American": [center_ll, (-105, 16), (-99, -16), anchors_ll["Latin American"]],
        "African/Middle Eastern": [center_ll, (-35, 23), (7, 27), anchors_ll["African/Middle Eastern"]],
    }
    for region, ctrl in routes.items():
        pts = []
        for lon, lat in ctrl:
            x, y = base.equal_earth_project(np.array([lon]), np.array([lat]))
            pts.append((float(x[0]), float(y[0])))
        path = MplPath(pts, [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])
        lw = link_lw(share[region])
        ax.add_patch(
            PathPatch(
                path,
                facecolor="none",
                edgecolor="#FFFFFF",
                linewidth=lw + 0.80,
                alpha=0.78,
                capstyle="round",
                joinstyle="round",
                zorder=3,
            )
        )
        ax.add_patch(
            PathPatch(
                path,
                facecolor="none",
                edgecolor=REGION_COLORS[region],
                linewidth=lw,
                alpha=0.30,
                capstyle="round",
                joinstyle="round",
                zorder=4,
            )
        )
        ax.add_patch(
            PathPatch(
                path,
                facecolor="none",
                edgecolor=REGION_COLORS[region],
                linewidth=max(0.22, lw * 0.42),
                alpha=0.95,
                capstyle="round",
                joinstyle="round",
                zorder=5,
            )
        )

    core_lw = link_lw(share["Anglo-American"])
    ax.add_patch(Circle((cx, cy), 0.034, facecolor="none", edgecolor=REGION_COLORS["Anglo-American"], linewidth=core_lw, alpha=0.18, zorder=5))
    ax.add_patch(Circle((cx, cy), 0.021, facecolor="none", edgecolor=REGION_COLORS["Anglo-American"], linewidth=0.52, alpha=0.20, zorder=6))
    ax.scatter([cx], [cy], s=8.2, color=text, edgecolor=bg, linewidth=0.38, zorder=7)
    ax.text(cx + 0.013, cy - 0.031, "Food.com", fontsize=3.85, weight="semibold", color=text, ha="left", va="center", path_effects=soft_halo, zorder=8)

    for region, (lon, lat) in anchors_ll.items():
        x, y = base.equal_earth_project(np.array([lon]), np.array([lat]))
        x, y = float(x[0]), float(y[0])
        if region != "Anglo-American":
            ax.scatter([x], [y], s=8.0, facecolor=bg, edgecolor=REGION_COLORS[region], linewidth=0.45, zorder=7)
            ax.scatter([x], [y], s=1.8, facecolor=REGION_COLORS[region], edgecolor="none", alpha=0.82, zorder=8)

    label_pos_ll = {
        "Anglo-American": (-125, 52.4),
        "Continental European": (11, 63.0),
        "Asian": (121, 45.8),
        "Latin American": (-92, -32.0),
        "African/Middle Eastern": (57, 8.8),
    }
    for region, (lon, lat) in label_pos_ll.items():
        x, y = base.equal_earth_project(np.array([lon]), np.array([lat]))
        ha = "right" if region in ["Anglo-American", "Latin American"] else "left"
        ax.text(
            float(x[0]),
            float(y[0]),
            REGION_LABELS[region],
            fontsize=3.72 if region != "African/Middle Eastern" else 3.56,
            color=text,
            ha=ha,
            va="center",
            path_effects=soft_halo,
            zorder=8,
        )

    leg_x, leg_y_top = 0.045, 0.260
    ax.text(leg_x, leg_y_top, "Cuisine-origin macro-region", transform=ax.transAxes, fontsize=4.05, color=text, ha="left", va="center", fontweight="bold")
    legend_regions = ["Anglo-American", "Continental European", "Latin American", "Asian", "African/Middle Eastern"]
    for i, region in enumerate(legend_regions):
        y = leg_y_top - 0.0285 - i * 0.0200
        ax.add_patch(Rectangle((leg_x, y - 0.0055), 0.0115, 0.0115, transform=ax.transAxes, facecolor=REGION_COLORS[region], edgecolor="none", alpha=0.96, zorder=20))
        ax.text(leg_x + 0.0168, y, REGION_LABELS[region], transform=ax.transAxes, fontsize=3.64, color=subt, ha="left", va="center", zorder=21)

    w_y = leg_y_top - 0.0285 - len(legend_regions) * 0.0200 - 0.0205
    ax.text(leg_x, w_y, "Link width = recipe share (%)", transform=ax.transAxes, fontsize=4.05, color=text, ha="left", va="center", fontweight="bold")
    for i, value in enumerate([3, 15, 50]):
        y = w_y - 0.0265 - i * 0.0195
        x0, x1 = leg_x, leg_x + 0.082
        lw = link_lw(value)
        ax.plot([x0, x1], [y, y], transform=ax.transAxes, color="#FFFFFF", linewidth=lw + 0.80, alpha=0.88, solid_capstyle="round", zorder=20)
        ax.plot([x0, x1], [y, y], transform=ax.transAxes, color="#4E4A45", linewidth=lw, alpha=0.58, solid_capstyle="round", zorder=21)
        ax.text(x1 + 0.016, y, f"{value}", transform=ax.transAxes, fontsize=3.64, color=subt, ha="left", va="center", zorder=21)

    right_x, right_w = 0.742, 0.236
    fig.text(right_x, 0.944, "Recipe share (%)", fontsize=5.35, fontweight="semibold", color=text, ha="left", va="top")
    pie_ax = fig.add_axes([right_x + 0.032, 0.642, 0.166, 0.265])
    pie_ax.set_aspect("equal")
    pie_ax.axis("off")
    vals = [share[region] for region in REGION_ORDER]
    colors = [REGION_COLORS[region] for region in REGION_ORDER]
    wedges, _ = pie_ax.pie(
        vals,
        colors=colors,
        startangle=96,
        counterclock=False,
        wedgeprops=dict(edgecolor=bg, linewidth=0.55, alpha=0.98),
    )
    for wedge, value, region in zip(wedges, vals, REGION_ORDER):
        angle = (wedge.theta2 + wedge.theta1) / 2
        rad = math.radians(angle)
        if value < 5:
            x0, y0 = 0.94 * math.cos(rad), 0.94 * math.sin(rad)
            x1, y1 = 1.15 * math.cos(rad), 1.15 * math.sin(rad)
            pie_ax.plot([x0, x1], [y0, y1], color="#6B6761", linewidth=0.30)
            pie_ax.text(x1, y1 + 0.020, f"{round(value):.0f}%", ha="center", va="center", fontsize=3.72, color=text)
        else:
            radius = 0.69 if value >= 10 else 0.75
            x, y = radius * math.cos(rad), radius * math.sin(rad)
            label_col = "#FFFFFF" if region == "Anglo-American" else text
            pie_ax.text(x, y, f"{round(value):.0f}%", ha="center", va="center", fontsize=3.92, color=label_col)

    bar_ax = fig.add_axes([right_x, 0.145, right_w, 0.330])
    bar_ax.set_facecolor(bg)
    bar_order = sorted(REGION_ORDER, key=lambda r: entry[r], reverse=True)
    ypos = np.arange(len(bar_order))
    vals_entry = np.array([entry[r] for r in bar_order])
    ci_entry = np.array([1.96 * entry_se[r] for r in bar_order])
    bar_colors = [REGION_COLORS[r] for r in bar_order]
    bar_ax.barh(ypos, vals_entry, color=bar_colors, alpha=0.90, height=0.40, edgecolor="none", zorder=2)
    bar_ax.errorbar(vals_entry, ypos, xerr=ci_entry, fmt="none", ecolor="#2B2B2B", elinewidth=0.34, capsize=1.05, capthick=0.34, alpha=0.74, zorder=3)
    bar_ax.set_xlim(0, 10.35)
    bar_ax.set_ylim(-0.6, len(bar_order) - 0.4)
    bar_ax.invert_yaxis()
    bar_ax.set_yticks(ypos)
    bar_ax.set_yticklabels([SHORT_LABELS[r] for r in bar_order], fontsize=4.0, color=text)
    bar_ax.set_xticks([0, 5, 10])
    bar_ax.set_xticklabels(["0", "5", "10"], fontsize=3.85, color=subt)
    bar_ax.tick_params(axis="y", length=0, pad=1.0)
    bar_ax.tick_params(axis="x", length=1.2, color="#AAA49B", pad=1.15)
    bar_ax.xaxis.grid(True, which="major", color=guide, linewidth=0.30, alpha=0.58)
    bar_ax.set_axisbelow(True)
    for spine in ["top", "right", "left"]:
        bar_ax.spines[spine].set_visible(False)
    bar_ax.spines["bottom"].set_color("#C8C2B8")
    bar_ax.spines["bottom"].set_linewidth(0.34)
    for y, value, ci in zip(ypos, vals_entry, ci_entry):
        bar_ax.text(min(value + ci + 0.13, 10.05), y, f"{value:.1f}", va="center", ha="left", fontsize=3.85, color=text)
    bar_ax.set_title("Household acceptance reviews (%)", fontsize=5.35, fontweight="semibold", color=text, loc="left", pad=4.4)
    bar_ax.set_xlabel("Share of text-bearing reviews", fontsize=3.68, color=subt, labelpad=2)

    out_base = outdir / "Figure_1"
    fig.savefig(out_base.with_suffix(".pdf"))
    fig.savefig(out_base.with_suffix(".svg"))
    fig.savefig(out_base.with_suffix(".png"), dpi=dpi)
    fig.savefig(out_base.with_suffix(".tiff"), dpi=600)
    plt.close(fig)
    print(out_base.with_suffix(".pdf"))
    print(out_base.with_suffix(".svg"))
    print(out_base.with_suffix(".png"))
    print(out_base.with_suffix(".tiff"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUTDIR)
    parser.add_argument("--dpi", type=int, default=600)
    args = parser.parse_args()
    draw(args.outdir, args.dpi)


if __name__ == "__main__":
    main()
