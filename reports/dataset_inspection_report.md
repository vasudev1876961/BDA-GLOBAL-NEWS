# Dataset Inspection Report

## 1. Executive Summary
The workspace contains a single large dataset: `GDELT.MASTERREDUCEDV2.TXT` (6.13 GB, **87,298,046** data rows, 17 tab-delimited columns). It is the GDELT 1.0 "reduced" event dataset (`DATE + ACTOR1 + ACTOR2 + EVENTCODE`), **not** raw news articles. Full article text, titles, URLs, and media outlet names are absent. Consequently, distributed Big Data processing, event-level analytics, temporal trends, actor networks, and geospatial mapping are **FULLY SUPPORTED**, while raw-text NLP modules (NER, article sentiment, BERTopic on prose) must be adapted to structured event/CAMEO/Goldstein proxies.

## 2. Workspace Inventory
- `GDELT.MASTERREDUCEDV2.TXT` (6,581,409,407 bytes)
- `reports/` (generated during Stage 1 inspection)
- No existing Python scripts, notebooks, virtual environments, or ZIP archives.

## 3. Dataset Inventory
See [dataset_inventory.csv](dataset_inventory.csv).

## 4. Dataset Descriptions
`GDELT.MASTERREDUCEDV2.TXT` is a tab-delimited UTF-8 file representing GDELT 1.0 reduced daily country/actor-level events.

## 5. Dataset File Sizes
- `6,581,409,407` bytes (~6.13 GB uncompressed).

## 6. Dataset Record Counts
- **Exact line count**: `87,298,047` (including 1 header row)
- **Exact data rows**: `87,298,046`

## 7. Column Names & Inferred Types
`Date` (String `YYYYMMDD`), `Source` (String), `Target` (String), `CAMEOCode` (String), `NumEvents` (Int), `NumArts` (Int), `QuadClass` (Int), `Goldstein` (Float), `SourceGeoType` (Int), `SourceGeoLat` (Float), `SourceGeoLong` (Float), `TargetGeoType` (Int), `TargetGeoLat` (Float), `TargetGeoLong` (Float), `ActionGeoType` (Int), `ActionGeoLat` (Float), `ActionGeoLong` (Float).

## 8. Missing-Value Analysis (500,000-Row Streaming Sample)
- `Date`, `Source`, `Target`, `CAMEOCode`, `NumEvents`, `NumArts`, `QuadClass`, `Goldstein`: **0.00%** missing.
- `SourceGeo*`: **6.69%** missing (`33,437` rows).
- `TargetGeo*`: **6.47%** missing (`32,361` rows).
- `ActionGeo*`: **1.72%** missing (`8,612` rows).

## 9. Duplicate Analysis
- **0** exact duplicates in the 500,000-row sample (expected, as the dataset is already pre-collapsed on `DATE+ACTOR1+ACTOR2+EVENTCODE`).

## 10. Data-Quality Assessment
- 1 row in the 500,000-row sample had 11 columns instead of 17 (trailing empty fields omitted). PySpark ingestion must handle variable column counts gracefully.

## 11. Text Availability
- **No full article text, titles, descriptions, or URLs.** Only structured CAMEO event codes and Actor codes (`Source`, `Target`).

## 12. Geographical Information Availability
- **Yes**: `ActionGeoLat`/`ActionGeoLong`, `SourceGeoLat`/`SourceGeoLong`, `TargetGeoLat`/`TargetGeoLong`, and `*GeoType` precision indicators.

## 13. Temporal Information Availability
- **Yes**: `Date` in `YYYYMMDD` format (sample range: `19790101` to `19810121`; full dataset covers 1979–2014).

## 14. Dataset Relationship Analysis
- Single dataset in workspace; no joins required.

## 15. GDELT-Specific Findings
- Confirmed as **GDELT 1.0 Reduced Event Dataset** (`GDELT.MASTERREDUCEDV2`), not raw GDELT daily exports.
- Contains `CAMEOCode`, `QuadClass` (1–4), `Goldstein` (-10 to +10), `NumEvents`, `NumArts`, `Source`/`Target` actors, and `*Geo*` coordinates.

## 16. Analytical Feasibility Matrix
See [analytical_feasibility_matrix.csv](analytical_feasibility_matrix.csv).

## 17. Dataset Limitations
- No article text, headlines, URLs, or news-source names.
- Cannot perform raw-text NER, article-level sentiment, or cross-outlet narrative comparison.

## 18. Recommended Dataset Selection
- **Primary**: `GDELT.MASTERREDUCEDV2.TXT` (87.3M rows).
- **Complementary (optional)**: Standard CAMEO code lookup table (to map `CAMEOCode` to human-readable event descriptions).

## 19. Recommended Project Architecture
- **Ingestion**: PySpark TSV reader → explicit 17-column schema (handling short rows).
- **Storage**: Snappy-compressed Parquet partitioned by `publication_year` / `publication_month`.
- **Analytics & NLP**: Spark SQL aggregations, CAMEO/Actor description mapping + TF-IDF/clustering, Goldstein/QuadClass tone analysis, geospatial heatmaps, actor-network analysis.
- **Benchmarking**: Pandas vs. PySpark, scalability (100k–5M+ rows), partition tuning, CSV vs. Parquet.
- **Dashboard**: Streamlit + Plotly connected to Parquet/summary tables.

## 20. Implementation Recommendations
- Configure Spark for CPU-only execution (`local[*]`, `4g`–`6g` driver memory) due to ~15.7 GiB total RAM and no NVIDIA GPU.
