import logging

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.main import create_app, create_app_from_environment
from meeting_rooms.seed import DATABASE_FILE_NAME, open_database
from tests.support import assert_error


def test_unreadable_database_is_reported_as_internal_error_in_the_common_shape(data_dir, caplog):
    app = create_app(data_dir, static_dir=None)
    (data_dir / DATABASE_FILE_NAME).write_bytes(b"this is not a sqlite database" * 100)

    with (
        caplog.at_level(logging.ERROR, logger="meeting_rooms"),
        TestClient(app, raise_server_exceptions=False) as client,
    ):
        response = client.get("/api/rooms")

    assert_error(response, 500, "internal_error", None)
    assert "Unhandled error" in caplog.text


def test_internal_error_does_not_leak_details(data_dir):
    app = create_app(data_dir, static_dir=None)
    (data_dir / DATABASE_FILE_NAME).write_bytes(b"garbage" * 100)

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/api/rooms")

    assert response.json()["error"]["message"] == "An unexpected error occurred."


def test_built_ui_is_served_at_root_and_api_paths_still_return_json(tmp_path, data_dir):
    ui = tmp_path / "dist"
    ui.mkdir()
    (ui / "index.html").write_text("<!doctype html><title>UI</title>", encoding="utf-8")

    with TestClient(create_app(data_dir, static_dir=ui)) as client:
        page = client.get("/")
        unknown_api = client.get("/api/unknown")
        missing_asset = client.get("/assets/missing.js")
        rooms = client.get("/api/rooms")

    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    assert "<title>UI</title>" in page.text
    assert_error(unknown_api, 404, "not_found", None)
    assert_error(missing_asset, 404, "not_found", None)
    assert rooms.status_code == 200


def test_only_the_built_ui_directory_is_served(tmp_path, data_dir):
    ui = tmp_path / "dist"
    ui.mkdir()
    (ui / "index.html").write_text("ui", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("outside", encoding="utf-8")

    with TestClient(create_app(data_dir, static_dir=ui)) as client:
        assert client.get("/../secret.txt").status_code == 404
        assert client.get("/%2e%2e/secret.txt").status_code == 404
        assert client.get("/.git/config").status_code == 404


def test_api_is_served_without_a_built_ui(data_dir, caplog):
    with caplog.at_level(logging.WARNING, logger="meeting_rooms"):
        client = TestClient(create_app(data_dir, static_dir=data_dir / "missing"))

    assert client.get("/api/rooms").status_code == 200
    assert_error(client.get("/"), 404, "not_found", None)
    assert "Browser UI not built" in caplog.text


def test_interactive_docs_and_schema_are_not_exposed(client):
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_environment_factory_stores_data_under_data_dir(tmp_path, monkeypatch):
    target = tmp_path / "from-env"
    monkeypatch.setenv("DATA_DIR", str(target))

    with TestClient(create_app_from_environment()) as client:
        assert client.get("/api/rooms").status_code == 200

    assert (target / DATABASE_FILE_NAME).is_file()


def test_environment_factory_defaults_to_data_in_the_working_directory(tmp_path, monkeypatch):
    monkeypatch.delenv("DATA_DIR", raising=False)
    monkeypatch.chdir(tmp_path)

    create_app_from_environment()

    assert (tmp_path / "data" / DATABASE_FILE_NAME).is_file()


def test_seed_reservation_with_a_non_canonical_id_is_refused(data_dir, tmp_path):
    seed = tmp_path / "seed.json"
    seed.write_text(
        '{"rooms": [{"id": "ab", "name": "A", "capacity": 2}], "reservations": ['
        '{"id": "res-1", "room_id": "ab", "date": "2027-01-01", "start": "09:00",'
        ' "end": "10:00", "title": "T", "attendees": 1, "status": "active"}]}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="must look like r-001"):
        open_database(data_dir, seed)

    assert not (data_dir / DATABASE_FILE_NAME).exists()
