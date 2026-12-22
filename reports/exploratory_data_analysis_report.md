# Exploratory Data Analysis (EDA) Report

## 1. EDA Engine (`src/analytics/eda_engine.py` & `eda_plots.py`)
Generates distributed Spark aggregations and interactive Plotly HTML charts in `reports/eda/`:
- `yearly_event_counts.csv` (+ YoY % change via Spark Window `lag`)
- `monthly_event_counts.csv`
- `quadclass_distribution.csv`
- `cameo_distribution.csv` (Top 100 CAMEO codes)
- `top_source_actors.csv` & `top_target_actors.csv`
- `actor_interactions.csv` (Top 1,000 `Source -> Target` pairs with `avg_goldstein`, `first_observed_date`, `last_observed_date`)

## 2. Limitations
- `Goldstein` and `QuadClass` are structured event-scale indicators, **not** article-level sentiment.
- Full-dataset EDA charts will be populated after manual execution of `scripts/run_eda.py`.
