"""Run the real built app against disposable seeded SQLite for browser tests."""

import sys
import tempfile
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from meeting_rooms.api import create_app  # noqa: E402 -- set root for direct script execution.

with tempfile.TemporaryDirectory(prefix="meeting-rooms-e2e-") as directory:
    uvicorn.run(create_app(Path(directory)), host="127.0.0.1", port=8765)
