"""Distributed Spark semantic enrichment using verified CAMEO & QuadClass mappings."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.semantic.cameo_dictionary import CAMEO_ROOT_CODES, QUADCLASS_LABELS


def enrich_with_cameo(df: DataFrame) -> DataFrame:
    """Add cameo_root_code, cameo_root_label, quadclass_label, and structured_event_description.

    Note: `structured_event_description` is a generated structured-event
    description from metadata fields, NOT original news article text.
    """
    cameo_map = F.create_map([F.lit(x) for kv in CAMEO_ROOT_CODES.items() for x in kv])
    qc_map = F.create_map([F.lit(x) for kv in QUADCLASS_LABELS.items() for x in kv])

    root_col = F.substring(F.col("CAMEOCode"), 1, 2)
    label_col = F.coalesce(cameo_map[root_col], F.lit("Unmapped CAMEO event"))
    qc_col = F.coalesce(qc_map[F.col("QuadClass")], F.lit("Unknown QuadClass"))

    desc_col = F.concat_ws(
        " | ",
        F.concat(F.lit("Actor "), F.coalesce(F.col("Source"), F.lit("UNKNOWN"))),
        F.concat(F.lit("Action "), label_col),
        F.concat(F.lit("Target "), F.coalesce(F.col("Target"), F.lit("UNKNOWN"))),
        F.concat(F.lit("Class "), qc_col),
    )

    return (
        df.withColumn("cameo_root_code", root_col)
        .withColumn("cameo_root_label", label_col)
        .withColumn("quadclass_label", qc_col)
        .withColumn("structured_event_description", desc_col)
    )
