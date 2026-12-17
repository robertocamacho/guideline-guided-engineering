"""Run the built app with a disposable database for the browser suite."""

import os
import signal
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def stop(_signal, _frame):
    raise SystemExit(0)


signal.signal(signal.SIGTERM, stop)
with tempfile.TemporaryDirectory(prefix="office-rooms-browser-") as data_dir:
    server = subprocess.Popen(
        [str(ROOT / "start.sh")],
        cwd=ROOT,
        env={**os.environ, "HOST": "127.0.0.1", "PORT": "8011", "DATA_DIR": data_dir},
    )
    try:
        raise SystemExit(server.wait())
    finally:
        server.terminate()
        server.wait(timeout=10)
