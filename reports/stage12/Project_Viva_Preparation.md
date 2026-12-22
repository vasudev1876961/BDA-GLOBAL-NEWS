# Project Viva Preparation Guide

## 2-Minute Explanation
We built an end-to-end Big Data Analytics platform for the GDELT 1.0 Reduced Event Dataset (6.13 GB, 87.3M records, 1979–2013) on a Windows 11 CPU-only laptop. Using PySpark 4.3.0, we ingested 87.3M records (quarantining 646 malformed rows), cleaned 86.5M records into Year-partitioned Snappy Parquet, ran distributed CAMEO/actor/geospatial aggregations, compared NMF/MiniBatchKMeans/LDA on structured-event descriptions, detected anomalies with Isolation Forest, and built a 7-page Streamlit dashboard backed by zero-copy DuckDB views and SQLite metadata.

## 25 Viva Questions & Concise Answers
1. **Is this a real-time system?** No, it is a batch/analytical platform over historical GDELT 1.0 data (1979–2013).
2. **Does the dataset contain news articles?** No, it contains 17 structured event fields (`Date`, `Source`, `Target`, `CAMEOCode`, `Goldstein`, etc.).
3. **What does the Goldstein score represent?** An event-level cooperation/conflict impact scale (-10 to +10), not article sentiment.
4. **Why was Spark selected instead of Pandas?** Pandas cannot load 6.13 GB / 87.3M rows into 15.73 GiB RAM; Spark processes data out-of-core in partitions.
5. **Why Parquet?** Columnar storage with Snappy compression reduced 6.13 GB TSV to ~1.56 GB and enables column pruning.
6. **What is the difference between Parquet and DuckDB?** Parquet is the file storage format; DuckDB is the embedded SQL engine that queries Parquet zero-copy.
7. **Why is SQLite used alongside DuckDB?** SQLite stores operational metadata (`dataset_registry`, `table_registry`), while DuckDB handles analytical SQL.
8. **Did the entire dataset undergo topic modelling?** No, Stage 6 topic modelling ran on a 10,000-row sample (`Year=2013` only).
9. **Why is Stage 6 topic evolution limited to 2013?** `df.limit(10000)` read from the first `Year=2013` Parquet partition.
10. **What is the silhouette score?** A clustering separation metric (-1 to +1); our 5k-row KMeans score (`0.1135`) indicates weak separation.
11. **Did all Stage 7 modules process the raw dataset?** No; 5 modules used Stage 5 aggregates, while `geospatial_intelligence.py` aggregated the 86.5M Parquet dataset in Spark.
12. **Were Stage 8 scalability benchmarks executed?** No, Stage 8 modules are implemented and unit-tested, but full benchmark runs are unexecuted.
13. **What does the 100% database consistency result prove?** DuckDB zero-copy views match their source CSV row counts identically.
14. **What is the difference between unit and integration testing?** Unit tests verify single functions; integration tests verify cross-stage data contracts.
15. **How are malformed rows handled?** Spark `PERMISSIVE` mode + `classify_records()` quarantines invalid rows (`646`) to `data/quarantine/`.
16. **Why preserve `CAMEOCode` as String?** To preserve leading zeros (e.g., `"043"`).
17. **Why `try_to_date` in Spark 4.3.0?** Spark 4.3.0 ANSI mode throws on `BADDATE` with `to_date`; `try_to_date` safely returns `NULL`.
18. **How does the dashboard stay fast?** It queries bounded DuckDB `vw_*` views with `st.cache_data(ttl=300)` instead of scanning 86.5M rows.
19. **Why are `pipeline_runs` and `data_lineage` empty?** Schemas exist in SQLite, but historical runs were not backfilled.
20. **What is `QuadClass`?** GDELT's 4-class event taxonomy: Verbal/Material Cooperation (1, 2) and Verbal/Material Conflict (3, 4).
21. **How are geographic hotspots computed?** Spark rounds valid `ActionGeoLat`/`ActionGeoLong` to 1-degree grid cells.
22. **Why NMF over LDA?** NMF handles short 4-clause TF-IDF event descriptions cleanly without multinomial bag-of-words assumptions.
23. **How are anomalies detected?** Robust median/MAD Z-score (`event_detection.py`) and Isolation Forest (`anomaly_detection.py`).
24. **What are the 61 pytest warnings?** Benign `pyspark` `FutureWarning` / `Pandas4Warning` notices for `pandas==3.1.2`.
25. **What is the main future improvement?** Multi-year stratified topic sampling and integrating a raw news-text corpus.
