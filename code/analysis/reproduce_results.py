"""Reproduce the core statistical results from the derived model data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf


warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "model"
REFERENCE = ROOT / "data" / "reference" / "verified_results.json"
OUT = ROOT / "outputs" / "results"
SEED = 42

OUTCOMES = {
    "Fam": ("Household acceptance", 100.0, "percentage points"),
    "Neg": ("Negative reviews", 100.0, "percentage points"),
    "Rating": ("Mean rating", 1.0, "stars"),
    "FiveStar": ("Five-star reviews", 100.0, "percentage points"),
    "Remake": ("Remake intention", 100.0, "percentage points"),
}


def safe_z(values: pd.Series) -> pd.Series:
    values = pd.Series(values, dtype=float)
    sd = values.std(ddof=1)
    if sd < 1e-12:
        return pd.Series(np.zeros(len(values)), index=values.index)
    return (values - values.mean()) / sd


def winsor(values: pd.Series, lower: float = 0.01, upper: float = 0.99) -> pd.Series:
    values = pd.Series(values, dtype=float)
    return values.clip(values.quantile(lower), values.quantile(upper))


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    recipes = pd.read_csv(DATA / "recipe_level.csv.gz", compression="gzip")
    recipes = recipes.rename(
        columns={
            "cuisine_label": "cuisine_primary",
            "recipe_category": "category_primary",
            "cultural_origin_region": "macro_region",
            "culinary_distance_z": "zDist_new",
            "relative_sustainability_z": "S_new",
            "author_cultural_memory_z": "CAS_text",
            "household_acceptance_share": "Fam_strict",
            "remake_intention_share": "Remake",
            "five_star_share": "FiveStar",
            "negative_review_share": "Neg",
            "mean_rating": "avg_rating",
            "n_text_reviews": "n_reviews_total",
            "calories_per_serving": "calories",
        }
    )
    reviews = pd.read_csv(DATA / "review_level.csv.gz", compression="gzip")
    reviews = reviews.rename(
        columns={
            "household_acceptance_signal": "has_fam",
            "remake_signal": "has_remake",
            "five_star": "is5",
            "negative_rating": "isneg",
            "cultural_memory_signal_intensity": "rev_dsem",
        }
    )
    if len(recipes) != 7_521 or len(reviews) != 219_576:
        raise RuntimeError(f"Unexpected sample: {len(recipes):,} recipes and {len(reviews):,} reviews")
    return recipes, reviews


def prepare_recipe_data(recipes: pd.DataFrame) -> pd.DataFrame:
    data = recipes.copy()
    data["zDist"] = safe_z(winsor(data["zDist_new"]))
    data["zS"] = safe_z(winsor(data["S_new"]))
    data["zCAS"] = safe_z(winsor(data["CAS_text"]))
    data["zIng"] = safe_z(data["n_ingredients"])
    data["zStep"] = safe_z(data["n_steps"])
    data["zCal"] = safe_z(winsor(data["calories"]))
    data["zLogN"] = safe_z(np.log(data["n_reviews_total"] + 1))
    data["weight"] = np.sqrt(data["n_reviews_total"].clip(lower=1))
    return data


def baseline_models(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    controls = "zCAS + zIng + zStep + zCal + zLogN"
    fixed_effects = "C(cuisine_primary) + C(category_primary)"
    outcome_specs = [
        ("Fam_strict", "Household acceptance", 100.0, "percentage points"),
        ("Neg", "Negative reviews", 100.0, "percentage points"),
        ("avg_rating", "Mean rating", 1.0, "stars"),
        ("FiveStar", "Five-star reviews", 100.0, "percentage points"),
        ("Remake", "Remake intention", 100.0, "percentage points"),
    ]
    rows = []
    models = {}
    for outcome, label, multiplier, unit in outcome_specs:
        formula = f"{outcome} ~ zDist + zS + {controls} + {fixed_effects}"
        model = smf.wls(formula, data=data, weights=data["weight"]).fit(cov_type="HC1")
        models[label] = model
        for term, term_label in (("zDist", "Culinary distance"), ("zS", "Relative sustainability")):
            rows.append(
                {
                    "outcome": label,
                    "predictor": term_label,
                    "beta": model.params[term] * multiplier,
                    "se": model.bse[term] * multiplier,
                    "p": model.pvalues[term],
                    "unit": unit,
                    "n_recipes": int(model.nobs),
                }
            )

    interaction_formula = f"Fam_strict ~ zDist * zS + {controls} + {fixed_effects}"
    interaction = smf.wls(interaction_formula, data=data, weights=data["weight"]).fit(cov_type="HC1")
    interaction_result = {
        "beta_pp": float(interaction.params["zDist:zS"] * 100),
        "se_pp": float(interaction.bse["zDist:zS"] * 100),
        "p": float(interaction.pvalues["zDist:zS"]),
    }
    return pd.DataFrame(rows), {"models": models, "interaction": interaction_result}


def crossfit_frame(reviews: pd.DataFrame, controls: pd.DataFrame, split_seed: int) -> pd.DataFrame:
    rng = np.random.RandomState(split_seed)
    split = reviews.copy()
    split["_random"] = rng.random(len(split))
    ranks = split.groupby("recipe_id")["_random"].rank(pct=True)
    split["split"] = np.where(ranks <= 0.5, "A", "B")

    resonance = {}
    outcomes = {}
    for group in ("A", "B"):
        subset = split.loc[split["split"].eq(group)]
        resonance[group] = (
            subset.groupby("recipe_id")
            .agg(resonance=("rev_dsem", "mean"), n_res=("rev_dsem", "count"))
            .reset_index()
        )
        outcomes[group] = (
            subset.groupby("recipe_id")
            .agg(
                Fam=("has_fam", "mean"),
                Remake=("has_remake", "mean"),
                Rating=("rating", "mean"),
                FiveStar=("is5", "mean"),
                Neg=("isneg", "mean"),
                n_out=("has_fam", "count"),
            )
            .reset_index()
        )

    ab = resonance["A"].merge(outcomes["B"], on="recipe_id", how="inner")
    ba = resonance["B"].merge(outcomes["A"], on="recipe_id", how="inner")
    frame = pd.concat([ab, ba], ignore_index=True).merge(controls, on="recipe_id", how="inner")
    frame = frame.loc[(frame["n_res"] >= 3) & (frame["n_out"] >= 3)].copy()
    frame["weight"] = np.sqrt(np.minimum(frame["n_res"], frame["n_out"]))
    frame["zResonance"] = safe_z(winsor(frame["resonance"]))
    frame["zDist"] = safe_z(winsor(frame["zDist_new"]))
    frame["zS"] = safe_z(winsor(frame["S_new"]))
    frame["zCAS"] = safe_z(winsor(frame["CAS_text"]))
    frame["zIng"] = safe_z(frame["n_ingredients"])
    frame["zStep"] = safe_z(frame["n_steps"])
    frame["zCal"] = safe_z(winsor(frame["calories"]))
    frame["zLogN"] = safe_z(np.log(frame["n_reviews_total"] + 1))
    frame["resonance_x_distance"] = frame["zResonance"] * frame["zDist"]
    return frame


def fit_crossfit(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    predictors = (
        "zResonance + zDist + zS + zCAS + resonance_x_distance + "
        "zIng + zStep + zCal + zLogN + C(cuisine_primary) + C(category_primary)"
    )
    rows = []
    raw_results = {}
    for outcome, (label, multiplier, unit) in OUTCOMES.items():
        formula = f"{outcome} ~ {predictors}"
        clustered = smf.wls(formula, data=frame, weights=frame["weight"]).fit(
            cov_type="cluster", cov_kwds={"groups": frame["recipe_id"]}
        )
        robust = smf.wls(formula, data=frame, weights=frame["weight"]).fit(cov_type="HC1")
        result = {
            "b_res": float(clustered.params["zResonance"]),
            "b_dist": float(clustered.params["zDist"]),
            "b_sus": float(clustered.params["zS"]),
            "b_cas": float(clustered.params["zCAS"]),
            "b_inter": float(clustered.params["resonance_x_distance"]),
            "se_inter_clu": float(clustered.bse["resonance_x_distance"]),
            "p_inter_clu": float(clustered.pvalues["resonance_x_distance"]),
            "se_inter_hc1": float(robust.bse["resonance_x_distance"]),
            "p_inter_hc1": float(robust.pvalues["resonance_x_distance"]),
            "n": int(clustered.nobs),
            "n_recipes": int(frame["recipe_id"].nunique()),
            "r2": float(clustered.rsquared),
            "outcome_mean": float(frame[outcome].mean()),
        }
        raw_results[outcome] = result
        rows.append(
            {
                "outcome": label,
                "resonance_beta": result["b_res"] * multiplier,
                "distance_beta": result["b_dist"] * multiplier,
                "sustainability_beta": result["b_sus"] * multiplier,
                "interaction_beta": result["b_inter"] * multiplier,
                "interaction_se_clustered": result["se_inter_clu"] * multiplier,
                "interaction_p_clustered": result["p_inter_clu"],
                "unit": unit,
                "n_stacked": result["n"],
                "n_recipes": result["n_recipes"],
            }
        )
    return pd.DataFrame(rows), raw_results


def crossfit_analysis(
    recipes: pd.DataFrame, reviews: pd.DataFrame, n_splits: int
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    controls = recipes[
        [
            "recipe_id",
            "zDist_new",
            "S_new",
            "CAS_text",
            "n_ingredients",
            "n_steps",
            "calories",
            "n_reviews_total",
            "cuisine_primary",
            "category_primary",
        ]
    ].copy()
    representative_frame = crossfit_frame(reviews, controls, SEED)
    representative_table, representative = fit_crossfit(representative_frame)

    stability_rows = []
    for index in range(n_splits):
        seed = SEED + index
        frame = crossfit_frame(reviews, controls, seed)
        _, result = fit_crossfit(frame)
        for outcome in OUTCOMES:
            stability_rows.append(
                {
                    "split": index + 1,
                    "seed": seed,
                    "outcome": OUTCOMES[outcome][0],
                    "interaction": result[outcome]["b_inter"] * OUTCOMES[outcome][1],
                    "unit": OUTCOMES[outcome][2],
                }
            )
        if n_splits > 1 and (index + 1) % 10 == 0:
            print(f"Completed {index + 1}/{n_splits} cross-fitted splits")
    stability_long = pd.DataFrame(stability_rows)
    stability = (
        stability_long.groupby(["outcome", "unit"], as_index=False)
        .agg(
            mean_interaction=("interaction", "mean"),
            sd_interaction=("interaction", "std"),
            p05=("interaction", lambda x: x.quantile(0.05)),
            p95=("interaction", lambda x: x.quantile(0.95)),
            direction_positive_pct=("interaction", lambda x: (x > 0).mean() * 100),
            n_splits=("interaction", "size"),
        )
    )
    return representative_table, stability, {"representative": representative, "long": stability_long}


def within_recipe_models(recipes: pd.DataFrame, reviews: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    frame = reviews.merge(recipes[["recipe_id", "zDist_new"]], on="recipe_id", how="inner")

    def fit(subset: pd.DataFrame) -> dict:
        work = subset.copy()
        groups = work.groupby("recipe_id")
        work["rating_dm"] = work["rating"] - groups["rating"].transform("mean")
        work["memory_dm"] = work["rev_dsem"] - groups["rev_dsem"].transform("mean")
        design = sm.add_constant(work["memory_dm"])
        model = sm.OLS(work["rating_dm"], design).fit(
            cov_type="cluster", cov_kwds={"groups": work["recipe_id"]}
        )
        return {
            "b": float(model.params["memory_dm"]),
            "se": float(model.bse["memory_dm"]),
            "p": float(model.pvalues["memory_dm"]),
            "n_reviews": int(len(work)),
            "n_recipes": int(work["recipe_id"].nunique()),
        }

    raw = {"overall": fit(frame)}
    frame["distance_group"] = pd.qcut(
        frame["zDist_new"], 3, labels=["low_distance", "medium_distance", "high_distance"]
    )
    for group in ("low_distance", "medium_distance", "high_distance"):
        raw[group] = fit(frame.loc[frame["distance_group"].eq(group)])
    table = pd.DataFrame(
        [
            {
                "stratum": key,
                "beta_stars": value["b"],
                "se": value["se"],
                "p": value["p"],
                "n_reviews": value["n_reviews"],
                "n_recipes": value["n_recipes"],
            }
            for key, value in raw.items()
        ]
    )
    return table, raw


def descriptive_results(recipes: pd.DataFrame, reviews: pd.DataFrame) -> dict:
    region_counts = recipes["macro_region"].value_counts().to_dict()
    return {
        "n_recipes": int(len(recipes)),
        "n_reviews": int(len(reviews)),
        "n_cuisine_labels": int(recipes["cuisine_primary"].nunique()),
        "macro_region_counts": {key: int(value) for key, value in region_counts.items()},
        "median_reviews_per_recipe": float(recipes["n_reviews_total"].median()),
        "reviews_per_recipe_q25": float(recipes["n_reviews_total"].quantile(0.25)),
        "reviews_per_recipe_q75": float(recipes["n_reviews_total"].quantile(0.75)),
        "household_acceptance_mean_pct": float(recipes["Fam_strict"].mean() * 100),
        "household_acceptance_sd_pct": float(recipes["Fam_strict"].std(ddof=1) * 100),
        "negative_review_rate_mean_pct": float(recipes["Neg"].mean() * 100),
        "mean_star_rating": float(recipes["avg_rating"].mean()),
        "five_star_rate_mean_pct": float(recipes["FiveStar"].mean() * 100),
        "remake_intention_mean_pct": float(recipes["Remake"].mean() * 100),
        "review_memory_any_count": int((reviews["rev_dsem"] > 0).sum()),
        "review_memory_any_prevalence_pct": float((reviews["rev_dsem"] > 0).mean() * 100),
        "review_memory_mean_intensity": float(reviews["rev_dsem"].mean()),
    }


def validation_report(results: dict, reference: dict, n_splits: int) -> tuple[pd.DataFrame, bool]:
    checks = []

    def check(label: str, reproduced: float, expected: float, tolerance: float = 1e-10) -> None:
        difference = abs(reproduced - expected)
        checks.append(
            {
                "check": label,
                "reproduced": reproduced,
                "reference": expected,
                "absolute_difference": difference,
                "tolerance": tolerance,
                "pass": difference <= tolerance,
            }
        )

    baseline = results["baseline"]
    reference_baseline = reference["baseline_household_acceptance_model"]
    check("baseline_distance_beta_pp", baseline["distance_beta_pp"], reference_baseline["distance_beta_pp"])
    check("baseline_distance_se_pp", baseline["distance_se_pp"], reference_baseline["distance_se_pp"])
    check(
        "baseline_sustainability_beta_pp",
        baseline["sustainability_beta_pp"],
        reference_baseline["sustainability_beta_pp"],
    )
    check("distance_x_sustainability_beta_pp", baseline["interaction_beta_pp"], reference_baseline["distance_x_sustainability_beta_pp"])
    check("distance_x_sustainability_p", baseline["interaction_p"], reference_baseline["distance_x_sustainability_p"])

    crossfit_keys = {
        "Fam": "household_acceptance",
        "Neg": "negative_review_rate",
        "Rating": "mean_star_rating",
        "FiveStar": "five_star_rate",
        "Remake": "remake_intention",
    }
    for source_key, reference_key in crossfit_keys.items():
        reproduced = results["crossfit_representative"][source_key]
        expected = reference["crossfitted_models"][reference_key]
        check(f"crossfit_{source_key}_interaction", reproduced["b_inter"], expected["b_inter"])
        check(f"crossfit_{source_key}_clustered_se", reproduced["se_inter_clu"], expected["se_inter_clu"])

    for group in ("overall", "low_distance", "medium_distance", "high_distance"):
        reproduced = results["within_recipe"][group]
        expected = reference["within_recipe_rating_models"][group]
        check(f"within_recipe_{group}_beta", reproduced["b"], expected["b"])
        check(f"within_recipe_{group}_se", reproduced["se"], expected["se"])

    if n_splits == 100:
        outcome_map = {
            "Household acceptance": "Fam",
            "Negative reviews": "Neg",
            "Mean rating": "Rating",
            "Five-star reviews": "FiveStar",
            "Remake intention": "Remake",
        }
        for _, row in results["stability_table"].iterrows():
            expected = reference["crossfitted_models"]["stability"][outcome_map[row["outcome"]]]
            multiplier = 1.0 if row["outcome"] == "Mean rating" else 100.0
            check(f"stability_{row['outcome']}_mean", row["mean_interaction"], expected["mean_b"] * multiplier, 1e-9)
            check(f"stability_{row['outcome']}_p05", row["p05"], expected["p05"] * multiplier, 1e-9)
            check(f"stability_{row['outcome']}_p95", row["p95"], expected["p95"] * multiplier, 1e-9)

    table = pd.DataFrame(checks)
    return table, bool(table["pass"].all())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--splits", type=int, default=100, help="Number of cross-fitted splits; use 100 for the full analysis")
    args = parser.parse_args()
    if args.splits < 1:
        raise ValueError("--splits must be at least 1")

    OUT.mkdir(parents=True, exist_ok=True)
    recipes, reviews = load_data()
    prepared = prepare_recipe_data(recipes)
    baseline_table, baseline_raw = baseline_models(prepared)
    crossfit_table, stability_table, crossfit_raw = crossfit_analysis(recipes, reviews, args.splits)
    within_table, within_raw = within_recipe_models(recipes, reviews)
    descriptives = descriptive_results(recipes, reviews)

    household_baseline = baseline_table.loc[
        baseline_table["outcome"].eq("Household acceptance")
    ].set_index("predictor")
    results = {
        "sample_and_descriptives": descriptives,
        "baseline": {
            "distance_beta_pp": float(household_baseline.loc["Culinary distance", "beta"]),
            "distance_se_pp": float(household_baseline.loc["Culinary distance", "se"]),
            "sustainability_beta_pp": float(household_baseline.loc["Relative sustainability", "beta"]),
            "sustainability_se_pp": float(household_baseline.loc["Relative sustainability", "se"]),
            "interaction_beta_pp": baseline_raw["interaction"]["beta_pp"],
            "interaction_se_pp": baseline_raw["interaction"]["se_pp"],
            "interaction_p": baseline_raw["interaction"]["p"],
        },
        "crossfit_representative": crossfit_raw["representative"],
        "within_recipe": within_raw,
        "n_crossfit_splits": args.splits,
    }
    results_for_validation = dict(results)
    results_for_validation["stability_table"] = stability_table
    with REFERENCE.open("r", encoding="utf-8-sig") as handle:
        reference = json.load(handle)
    validation, passed = validation_report(results_for_validation, reference, args.splits)

    baseline_table.to_csv(OUT / "baseline_cross_outcome_models.csv", index=False)
    crossfit_table.to_csv(OUT / "crossfitted_models_seed42.csv", index=False)
    stability_table.to_csv(OUT / "crossfit_stability_summary.csv", index=False)
    crossfit_raw["long"].to_csv(OUT / "crossfit_split_estimates.csv", index=False)
    within_table.to_csv(OUT / "within_recipe_rating_models.csv", index=False)
    validation.to_csv(OUT / "validation_against_reference.csv", index=False)
    with (OUT / "reproduced_core_results.json").open("w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)
    (OUT / "VALIDATION_STATUS.txt").write_text(
        "PASS\n" if passed else "FAIL\n", encoding="ascii"
    )

    print(f"Recipes: {len(recipes):,}")
    print(f"Reviews: {len(reviews):,}")
    print(f"Cross-fitted splits: {args.splits}")
    print(f"Validation: {'PASS' if passed else 'FAIL'}")
    print(OUT)
    if not passed:
        failed = validation.loc[~validation["pass"]]
        print(failed.to_string(index=False))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
