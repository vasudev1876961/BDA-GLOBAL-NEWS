"""Pure calculation helpers for throughput, retention, and compression ratio."""

from pathlib import Path


def compute_throughput(records: int, duration_seconds: float) -> float:
    """Return records per second."""
    if duration_seconds <= 0:
        return 0.0
    return round(records / duration_seconds, 2)


def compute_retention_pct(output_records: int, input_records: int) -> float:
    """Return percentage of records retained."""
    if input_records <= 0:
        return 0.0
    return round(output_records / input_records * 100.0, 4)


def compute_compression_ratio(uncompressed_bytes: int, compressed_bytes: int) -> float:
    """Return uncompressed / compressed size ratio."""
    if compressed_bytes <= 0:
        return 0.0
    return round(uncompressed_bytes / compressed_bytes, 3)


def get_dir_bytes(path: Path) -> int:
    """Return total byte size of files in a directory."""
    if not path.exists():
        return 0
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
