"""Shared fixtures for Acceptance BDD step definitions."""

from pathlib import Path

import pytest


@pytest.fixture
def bdd_context(tmp_path: Path) -> dict:
    """Context dictionary shared between Given, When, Then steps of a scenario."""
    return {"tmp_path": tmp_path}
