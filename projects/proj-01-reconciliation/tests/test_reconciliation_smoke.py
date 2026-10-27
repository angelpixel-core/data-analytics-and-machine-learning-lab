"""Smoke test for Project 01 Reconciliation."""

import pytest


@pytest.mark.unit
def test_reconciliation_structure():
    from pathlib import Path

    proj_root = Path(__file__).parent.parent
    assert (proj_root / "src").is_dir()
    assert (proj_root / "sql").is_dir()
    assert (proj_root / "deliverables").is_dir()
