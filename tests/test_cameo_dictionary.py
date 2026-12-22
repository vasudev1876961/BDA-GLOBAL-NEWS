"""Unit tests for CAMEO dictionary."""

from src.semantic.cameo_dictionary import lookup_cameo_root


def test_lookup_preserves_leading_zeros():
    root, label = lookup_cameo_root("043")
    assert root == "04"
    assert label == "Consult"


def test_lookup_unmapped_and_none():
    assert lookup_cameo_root("999") == ("99", "Unmapped CAMEO event")
    assert lookup_cameo_root(None) == ("UNKNOWN", "Unmapped CAMEO event")
