"""Create Figure 2: adjusted gradients, profiles, and model estimates."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize

import plotting_utils as base


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "model"
REFERENCE = ROOT / "data" / "reference" / "verified_results.json"
OUT = ROOT / "outputs"
FIG_DIR = OUT / "figures"
SRC_DIR = OUT / "source_data"
FIG_DIR.mkdir(parents=True, exist_ok=True)
SRC_DIR.mkdir(parents=True, exist_ok=True)

ENTRY_CMAP = LinearSegmentedColormap.from_list(
    "entry_profile", ["#B94835", "#D98A55", "#F0E1B4", "#91B7A2", "#197D72"]
)

DISTANCE_COLOR = "#A33F35"
SUSTAINABILITY_COLOR = "#C17A1B"
NEUTRAL_COLOR = "#66737D"


def configure_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "font.size": 6.4,
            "axes.linewidth": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def load_data() -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(DATA / "recipe_level.csv.gz", compression="gzip").rename(
        columns={
            "culinary_distance_z": "zDist_new",
            "relative_sustainability_z": "S_new",
            "household_acceptance_share": "Fam_strict",
        }
    )
    with REFERENCE.open("r", encoding="utf-8-sig") as handle:
        verified = json.load(handle)
    return df, verified


def binned_means(df: pd.DataFrame, x_col: str, label: str, bins: int = 13) -> pd.DataFrame:
    work = df[[x_col, "Fam_strict", "recipe_id"]].dropna().copy()
    work["x_w"] = base.winsor(work[x_col], 0.02, 0.98)
    work["bin"] = pd.qcut(work["x_w"], bins, duplicates="drop")
    out = (
        work.groupby("bin", observed=False)
        .agg(
            x=(x_col, "mean"),
            household_acceptance_pct=("Fam_strict", lambda x: x.mean() * 100),
            n_recipes=("recipe_id", "count"),
        )
        .reset_index(drop=True)
    )
    out["predictor"] = label
    return out


def trend_frame(verified: dict) -> pd.DataFrame:
    b = verified["baseline_household_acceptance_model"]
    mean = verified["descriptives"]["household_acceptance_mean_pct"]
    x = np.linspace(-2.0, 2.0, 220)
    rows = []
    specs = [
        ("Culinary distance", b["distance_beta_pp"], b["distance_se_pp"]),
        ("Relative sustainability", b["sustainability_beta_pp"], b["sustainability_se_pp"]),
    ]
    for label, beta, se in specs:
        pred = mean + beta * x
        delta = 1.96 * se * np.abs(x)
        for xi, yi, lo, hi in zip(x, pred, pred - delta, pred + delta):
            rows.append({"predictor": label, "x": xi, "predicted_pct": yi, "lo": lo, "hi": hi, "beta": beta})
    out = pd.DataFrame(rows)
    out.to_csv(SRC_DIR / "Fig2a_parallel_adjusted_trends_source.csv", index=False)
    return out


def coefficient_frame(verified: dict) -> pd.DataFrame:
    b = verified["baseline_household_acceptance_model"]
    coef = pd.DataFrame(
        [
            ("Culinary distance", b["distance_beta_pp"], b["distance_se_pp"], b["distance_p"]),
            ("Relative sustainability", b["sustainability_beta_pp"], b["sustainability_se_pp"], b["sustainability_p"]),
            ("Distance x sustainability", b["distance_x_sustainability_beta_pp"], b["distance_x_sustainability_se_pp"], b["distance_x_sustainability_p"]),
        ],
        columns=["term", "beta", "se", "p"],
    )
    coef["lo"] = coef["beta"] - 1.96 * coef["se"]
    coef["hi"] = coef["beta"] + 1.96 * coef["se"]
    coef.to_csv(SRC_DIR / "Fig2c_baseline_coefficients_source.csv", index=False)
    return coef


def combined_profiles(verified: dict) -> pd.DataFrame:
    b = verified["baseline_household_acceptance_model"]
    mean = verified["descriptives"]["household_acceptance_mean_pct"]
    rows = []
    for distance_label, distance in [("Low distance", -1), ("High distance", 1)]:
        for sustainability_label, sustainability in [("Low sustainability", -1), ("High sustainability", 1)]:
            entry = (
                mean
                + b["distance_beta_pp"] * distance
                + b["sustainability_beta_pp"] * sustainability
                + b["distance_x_sustainability_beta_pp"] * distance * sustainability
            )
            rows.append(
                {
                    "distance_label": distance_label,
                    "sustainability_label": sustainability_label,
                    "distance_z": distance,
                    "sustainability_z": sustainability,
                    "predicted_pct": entry,
                }
            )
    out = pd.DataFrame(rows)
    out.to_csv(SRC_DIR / "Fig2b_combined_profile_predictions_source.csv", index=False)
    return out


def plot_parallel_trends(ax: plt.Axes, df: pd.DataFrame, verified: dict, trends: pd.DataFrame) -> None:
    colors = {"Culinary distance": DISTANCE_COLOR, "Relative sustainability": SUSTAINABILITY_COLOR}
    bin_specs = [
        ("Culinary distance", "zDist_new"),
        ("Relative sustainability", "S_new"),
    ]
    all_bins = [binned_means(df, col, label) for label, col in bin_specs]
    combined_bins = pd.concat(all_bins, ignore_index=True)
    n_min = combined_bins["n_recipes"].min()
    n_max = combined_bins["n_recipes"].max()
    for bins in all_bins:
        label = bins["predictor"].iloc[0]
        sizes = 12 + 42 * (bins["n_recipes"] - n_min) / (n_max - n_min + 1e-9)
        ax.scatter(
            bins["x"],
            bins["household_acceptance_pct"],
            s=sizes,
            marker="o",
            color=colors[label],
            alpha=0.62,
            edgecolor="white",
            linewidth=0.45,
            zorder=3,
        )
    combined_bins.to_csv(SRC_DIR / "Fig2a_binned_means_source.csv", index=False)

    for label in ["Culinary distance", "Relative sustainability"]:
        sub = trends[trends["predictor"] == label]
        ax.fill_between(sub["x"].to_numpy(), sub["lo"].to_numpy(), sub["hi"].to_numpy(), color=colors[label], alpha=0.16, linewidth=0)
        ax.plot(sub["x"], sub["predicted_pct"], color=colors[label], linewidth=1.85, zorder=4)
        end = sub.iloc[-1]
        ax.text(
            1.48,
            end["predicted_pct"] + (0.06 if label == "Culinary distance" else -0.10),
            f"{label}\n{end['beta']:+.2f} pp/SD",
            ha="right",
            va="center",
            fontsize=5.45,
            color=colors[label],
            fontweight="bold",
        )

    ax.axvline(0, color="#C7CBD0", linewidth=0.7)
    ax.set_xlim(-2.05, 2.05)
    ax.set_ylim(5.9, 10.3)
    ax.set_xlabel("Predictor value (z)")
    ax.set_ylabel("Household acceptance reviews (%)")
    ax.set_title("a  Parallel adjusted gradients", loc="left", fontsize=8.0, fontweight="bold")
    ax.grid(axis="y", color="#ECECEC", linewidth=0.55)
def plot_profile_matrix(ax: plt.Axes, profile: pd.DataFrame) -> None:
    mat = profile.pivot(index="sustainability_label", columns="distance_label", values="predicted_pct").loc[
        ["High sustainability", "Low sustainability"], ["Low distance", "High distance"]
    ]
    im = ax.imshow(mat.to_numpy(), cmap=ENTRY_CMAP, norm=Normalize(6.3, 9.8), aspect="auto")
    ax.set_xticks([0, 1], ["Low\ndistance", "High\ndistance"], fontsize=5.9)
    ax.set_yticks([0, 1], ["High\nsustainability", "Low\nsustainability"], fontsize=5.9)
    ax.tick_params(length=0)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ax.text(j, i, f"{mat.iloc[i, j]:.1f}%", ha="center", va="center", fontsize=8.0, color="#262626", fontweight="bold")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("b  Combined profiles", loc="left", fontsize=8.0, fontweight="bold")
    cax = ax.inset_axes([1.035, 0.19, 0.035, 0.62])
    cb = plt.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=5, length=2)
    cb.set_label("%", fontsize=5.2)


def plot_coefficients(ax: plt.Axes, coef: pd.DataFrame) -> None:
    y = np.arange(len(coef))[::-1]
    colors = [DISTANCE_COLOR, SUSTAINABILITY_COLOR, NEUTRAL_COLOR]
    ax.axvline(0, color="#AEB5BC", linewidth=0.75)
    ax.errorbar(coef["beta"], y, xerr=1.96 * coef["se"], fmt="none", ecolor="#383838", elinewidth=0.8, capsize=2.2, zorder=2)
    ax.scatter(coef["beta"], y, s=[26, 26, 20], color=colors, edgecolor="white", linewidth=0.55, zorder=3)
    for yi, row in zip(y, coef.itertuples(index=False)):
        p_text = "P < .001" if row.p < 0.001 else f"P = {row.p:.3f}".replace("0.", ".")
        label = f"{row.beta:+.2f}; {p_text}"
        ax.text(row.beta, yi + 0.26, label, ha="center", va="bottom", fontsize=5.3, color="#333333")
    ax.set_yticks(y, coef["term"], fontsize=5.5)
    ax.tick_params(axis="y", pad=1.0)
    ax.set_xlabel("Coefficient (pp per SD)")
    ax.set_title("c  Baseline model estimates", loc="left", fontsize=8.0, fontweight="bold")
    ax.set_xlim(-1.25, 0.20)
    ax.set_ylim(-0.65, len(coef) - 0.35)
    ax.grid(axis="x", color="#ECECEC", linewidth=0.55)


def make_figure() -> None:
    configure_style()
    df, verified = load_data()
    trends = trend_frame(verified)
    profiles = combined_profiles(verified)
    coef = coefficient_frame(verified)

    fig = plt.figure(figsize=(7.72, 4.15))
    gs = fig.add_gridspec(
        2,
        6,
        width_ratios=[1.10, 1.10, 1.10, 0.34, 1.0, 1.0],
        height_ratios=[1.0, 1.0],
        left=0.078,
        right=0.975,
        bottom=0.155,
        top=0.945,
        wspace=0.52,
        hspace=0.62,
    )
    ax_a = fig.add_subplot(gs[:, :3])
    ax_b = fig.add_subplot(gs[0, 4:])
    ax_c = fig.add_subplot(gs[1, 4:])
    plot_parallel_trends(ax_a, df, verified, trends)
    plot_profile_matrix(ax_b, profiles)
    plot_coefficients(ax_c, coef)
    out_base = FIG_DIR / "Figure_2"
    fig.savefig(out_base.with_suffix(".pdf"), bbox_inches="tight")
    fig.savefig(out_base.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(out_base.with_suffix(".png"), dpi=500, bbox_inches="tight")
    fig.savefig(out_base.with_suffix(".tiff"), dpi=600, bbox_inches="tight")
    plt.close(fig)
    print(out_base.with_suffix(".pdf"))
    print(out_base.with_suffix(".svg"))
    print(out_base.with_suffix(".png"))


if __name__ == "__main__":
    make_figure()
