import pytest
from ultraf.studio.manifest import asset_path


def test_asset_path_traversal():
    with pytest.raises(ValueError):
        asset_path("../secret")
