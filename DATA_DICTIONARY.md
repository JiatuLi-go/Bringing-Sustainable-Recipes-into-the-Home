# Data dictionary

## Recipe-level data

`data/model/recipe_level.csv.gz` contains one row per recipe (`n = 7,521`).

| Variable | Definition |
|---|---|
| `recipe_id` | De-identified recipe identifier |
| `cuisine_label` | Primary cuisine label |
| `recipe_category` | Recipe category |
| `cultural_origin_region` | Cultural-origin macro-region |
| `culinary_distance_z` | Standardized culinary-distance input |
| `relative_sustainability_z` | Standardized relative-sustainability input |
| `author_cultural_memory_z` | Author-text cultural-food-memory signal |
| `household_acceptance_share` | Share of reviews containing a household-acceptance signal |
| `remake_intention_share` | Share of reviews containing remake intention |
| `five_star_share` | Share of five-star reviews |
| `negative_review_share` | Share of negative ratings |
| `mean_rating` | Mean star rating |
| `n_text_reviews` | Number of eligible text reviews |
| `n_ingredients` | Ingredient count |
| `n_steps` | Preparation-step count |
| `calories_per_serving` | Calories per serving used as a covariate |

## Review-level data

`data/model/review_level.csv.gz` contains one row per eligible review (`n = 219,576`). Text and user identifiers are excluded.

| Variable | Definition |
|---|---|
| `recipe_id` | Recipe identifier linking to the recipe-level file |
| `rating` | Review star rating |
| `household_acceptance_signal` | Indicator for household-acceptance language |
| `remake_signal` | Indicator for remake-intention language |
| `five_star` | Five-star indicator |
| `negative_rating` | Negative-rating indicator |
| `cultural_memory_signal_intensity` | Cultural-food-memory signal intensity (observed range: 0-2) |

## Other files

`data/source/figure_and_table_source_data.xlsx` contains the values underlying Figures 1-2, Figures S1-S2, Tables 1-4, and Tables S1-S7. `data/lexicon/cultural_food_memory_lexicon.csv` lists the retained lexical terms and their domains. Share variables are stored on a 0-1 scale unless a table or column name explicitly identifies percentages.
