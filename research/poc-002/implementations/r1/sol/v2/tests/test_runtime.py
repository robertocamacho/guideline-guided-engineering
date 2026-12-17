"""Exercise the delivered launcher, built assets, restart and data-directory reset."""

import json
import os
import shutil
import socket
import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from backend.storage import ROOT


@contextmanager
def running_server(data: Path) -> Iterator[str]:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env = {**os.environ, "HOST": "127.0.0.1", "PORT": str(port), "DATA_DIR": str(data)}
    with subprocess.Popen(
        [str(ROOT / "start.sh")],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ) as process:
        base = f"http://127.0.0.1:{port}"
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise AssertionError("The application exited during startup.")
                try:
                    with urlopen(f"{base}/api/rooms", timeout=1):
                        break
                except URLError:
                    time.sleep(0.05)
            else:
                raise AssertionError("The application did not become ready.")
            yield base
        finally:
            process.terminate()
            process.wait(timeout=10)


def test_launcher_serves_build_and_persists_then_resets(tmp_path: Path) -> None:
    data = tmp_path / "office data"
    with running_server(data) as base:
        with urlopen(base, timeout=5) as response:
            html = response.read().decode()
            assert response.headers.get_content_type() == "text/html"
            assert "Gather" in html
            assert "/assets/" in html
        payload = json.dumps({"id": "runtime-room", "name": "Runtime", "capacity": 5}).encode()
        request = Request(
            f"{base}/api/rooms",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=5) as response:
            assert response.status == 201
    assert (data / "reservations.sqlite3").is_file()
    with (
        running_server(data) as base,
        urlopen(f"{base}/api/rooms/runtime-room", timeout=5) as response,
    ):
        assert json.load(response)["name"] == "Runtime"
    shutil.rmtree(data)
    with running_server(data) as base, urlopen(f"{base}/api/rooms", timeout=5) as response:
        assert len(json.load(response)["rooms"]) == 4
