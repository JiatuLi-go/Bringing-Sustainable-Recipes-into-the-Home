from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
SOURCE_WORKBOOK = ROOT / "data" / "source" / "figure_and_table_source_data.xlsx"
OUT = ROOT / "outputs" / "figures"
SOURCE = ROOT / "outputs" / "source_data"

COLORS = {
    "teal": "#138F86",
    "ochre": "#C47A12",
    "brick": "#B44435",
    "blue": "#3D73B9",
    "slate": "#596875",
    "light": "#D9DEE2",
}


def configure() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "font.size": 7,
            "axes.linewidth": 0.75,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.major.width": 0.65,
            "ytick.major.width": 0.65,
            "legend.frameon": False,
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def save_figure(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for suffix, kwargs in {
        ".png": {"dpi": 400},
        ".tiff": {"dpi": 600},
        ".pdf": {},
        ".svg": {},
    }.items():
        fig.savefig(OUT / f"{stem}{suffix}", bbox_inches="tight", facecolor="white", **kwargs)


def make_stability_figure() -> None:
    df = pd.read_excel(SOURCE_WORKBOOK, sheet_name="FigS1_TableS6A")
    SOURCE.mkdir(parents=True, exist_ok=True)
    df.to_csv(SOURCE / "Figure_S1_crossfit_stability_source.csv", index=False)

    pct = df.loc[~df["outcome"].eq("Mean rating")].reset_index(drop=True)
    rating = df.loc[df["outcome"].eq("Mean rating")].iloc[0]
    labels = ["Household acceptance", "Negative reviews", "Five-star reviews", "Remake intention"]
    colors = [COLORS["teal"], COLORS["brick"], COLORS["slate"], COLORS["ochre"]]

    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(7.1, 3.15), gridspec_kw={"width_ratios": [3.25, 1.25], "wspace": 0.42}
    )
    y = np.arange(len(labels))[::-1]
    ax.axvline(0, color="#9AA3AA", lw=0.8, zorder=0)
    for yi, (_, row), color in zip(y, pct.iterrows(), colors):
        ax.plot([row["p05"], row["p95"]], [yi, yi], color=color, lw=3.0, solid_capstyle="round")
        ax.scatter(row["split_mean_interaction"], yi, s=34, color=color, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_yticks(y, labels)
    ax.set_xlabel("Interaction estimate (percentage points)")
    ax.set_xlim(-0.31, 0.43)
    ax.grid(axis="x", color="#E7EAEC", lw=0.6)
    ax.text(-0.04, 1.04, "a", transform=ax.transAxes, fontweight="bold", fontsize=9)

    ax2.axvline(0, color="#9AA3AA", lw=0.8, zorder=0)
    ax2.plot([rating["p05"], rating["p95"]], [0, 0], color=COLORS["blue"], lw=3.0, solid_capstyle="round")
    ax2.scatter(rating["split_mean_interaction"], 0, s=34, color=COLORS["blue"], edgecolor="white", linewidth=0.8, zorder=3)
    ax2.set_yticks([0], ["Mean rating"])
    ax2.set_xlabel("Interaction estimate (stars)")
    ax2.set_xlim(0.0045, 0.0115)
    ax2.grid(axis="x", color="#E7EAEC", lw=0.6)
    ax2.text(-0.10, 1.04, "b", transform=ax2.transAxes, fontweight="bold", fontsize=9)
    fig.text(
        0.99,
        0.02,
        "Lines show the 5th-95th percentile range; points show the mean of 100 splits",
        ha="right",
        va="bottom",
        color="#586169",
        fontsize=6.5,
    )
    fig.subplots_adjust(left=0.25, right=0.98, bottom=0.24, top=0.93)
    save_figure(fig, "Figure_S1_crossfit_stability")
    plt.close(fig)


def make_conditional_slope_figure() -> None:
    df = pd.read_excel(SOURCE_WORKBOOK, sheet_name="FigS2_TableS6B")
    SOURCE.mkdir(parents=True, exist_ok=True)
    df.to_csv(SOURCE / "Figure_S2_conditional_distance_slopes_source.csv", index=False)

    x = np.linspace(-1, 1, 100)
    colors = [COLORS["brick"], COLORS["slate"], COLORS["teal"]]
    labels = ["Low resonance (-1 SD)", "Mean resonance", "High resonance (+1 SD)"]

    fig, ax = plt.subplots(figsize=(7.1, 3.45))
    for (_, row), color, label in zip(df.iterrows(), colors, labels):
        y = row["distance_slope_pp_per_sd"] * x
        ax.plot(x, y, color=color, lw=2.3, label=label)
        ax.scatter([1], [row["distance_slope_pp_per_sd"]], s=27, color=color, zorder=3)
    ax.axhline(0, color="#AAB1B6", lw=0.7)
    ax.axvline(0, color="#AAB1B6", lw=0.7)
    ax.set_xlabel("Culinary distance (z)")
    ax.set_ylabel("Model-implied change in household acceptance\n(percentage points)")
    ax.set_xlim(-1.05, 1.12)
    ax.set_ylim(-1.18, 1.18)
    ax.grid(color="#E7EAEC", lw=0.6)
    ax.legend(loc="lower left", ncol=3, bbox_to_anchor=(0.0, 1.01), columnspacing=1.4, handlelength=2.1)
    ax.annotate(
        "43.1% attenuation",
        xy=(1, df.iloc[2]["distance_slope_pp_per_sd"]),
        xytext=(0.45, -0.12),
        arrowprops={"arrowstyle": "-", "color": COLORS["teal"], "lw": 0.8},
        color=COLORS["teal"],
        fontsize=7,
        fontweight="bold",
    )
    fig.subplots_adjust(left=0.15, right=0.98, bottom=0.19, top=0.80)
    save_figure(fig, "Figure_S2_conditional_distance_slopes")
    plt.close(fig)


def main() -> None:
    configure()
    make_stability_figure()
    make_conditional_slope_figure()
    print(OUT)


if __name__ == "__main__":
    main()
