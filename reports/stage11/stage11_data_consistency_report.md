# Stage 11 Data Consistency Report

| DuckDB View | Source CSV | DuckDB Rows | CSV Rows | Match |
|---|---|---|---|---|
| `yearly_event_summary` | `data/processed/eda/yearly_event_counts.csv` | 36 | 36 | Yes |
| `event_category_summary` | `data/processed/stage5/event_category_counts.csv` | 24 | 24 | Yes |
| `actor_activity` | `data/processed/stage5/actor_centrality.csv` | 105 | 105 | Yes |
| `topic_profiles` | `data/processed/stage6/topic_profiles/topic_profiles.csv` | 6 | 6 | Yes |
| `geographic_hotspots` | `data/processed/stage7/geospatial_intelligence/geographic_event_hotspots.csv` | 500 | 500 | Yes |
