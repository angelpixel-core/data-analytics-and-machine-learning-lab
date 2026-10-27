"""Smoke test for shared modules."""

import pytest


@pytest.mark.unit
def test_shared_package_import():
    import shared
    import shared.db
    import shared.generators
    import shared.utils

    assert shared is not None
    assert shared.generators is not None
    assert shared.db is not None
    assert shared.utils is not None
