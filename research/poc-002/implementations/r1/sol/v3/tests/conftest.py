from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.api import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    with TestClient(create_app(tmp_path)) as browser:
        yield browser
