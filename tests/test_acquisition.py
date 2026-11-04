"""
Unit tests for data acquisition module.
"""

import pytest
from pathlib import Path
from src.acquisition import get_or_fetch_dataset

def test_laureates_structure(tmp_path: Path):
    """Test fetching and basic key structure of laureates dataset."""
    # Use temporary directory for testing cache to avoid polluting data/raw
    data = get_or_fetch_dataset("laureates", raw_dir=tmp_path)
    assert isinstance(data, dict)
    assert "laureates" in data
    assert isinstance(data["laureates"], list)
    assert len(data["laureates"]) > 0

    # Test basic mandatory schema keys on first laureate item
    sample_laureate = data["laureates"][0]
    assert "id" in sample_laureate
    assert "nobelPrizes" in sample_laureate or "prizes" in sample_laureate


def test_prizes_structure(tmp_path: Path):
    """Test fetching and basic key structure of prizes dataset."""
    data = get_or_fetch_dataset("prizes", raw_dir=tmp_path)
    assert isinstance(data, dict)
    assert "nobelPrizes" in data
    assert isinstance(data["nobelPrizes"], list)
    assert len(data["nobelPrizes"]) > 