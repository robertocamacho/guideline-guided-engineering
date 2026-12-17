from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.main import create_app


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    return tmp_path / "data"


@pytest.fixture
def client(data_dir: Path) -> Iterator[TestClient]:
    """API client over a fresh database seeded from fixtures/seed.json (no browser UI)."""
    with TestClient(create_app(data_dir, static_dir=None)) as test_client:
        yield test_client
