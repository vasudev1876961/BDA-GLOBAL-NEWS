# Stage 5 Compatibility & Performance Audit

## 1. Pandas 3.1.2 vs PySpark 4.3.0
- PySpark 4.3.0 emits a `FutureWarning` for `pandas >= 3.0.0`.
- **Decision**: Keep `pandas==3.1.2` without downgrading, because `.toPandas()` is only called on small aggregated summary tables (5–1,000 rows) and all tests pass cleanly.

## 2. Spark `WindowExec: No Partition Defined`
- Audited `src/analytics/eda_engine.py`: `Window.orderBy("Year")` in `compute_yearly_trends()` operates on **~36 aggregated yearly rows** (after `groupBy("Year")`), not on the 86.5M raw rows.
- **Decision**: Keep as-is; partitioning 36 rows would add unnecessary overhead.
