from pathlib import Path

import pytest


@pytest.fixture
def ontology_path() -> Path:
    return Path(__file__).parents[1] / "ontology" / "domain.ttl"
