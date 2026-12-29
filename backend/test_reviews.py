import sqlite3
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "MODE", "demo")
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.sqlite")


def test_independent_reviews_and_restart():
    body = {"reviewer": "A", "reason": "Occluded", "decision": "uncertain"}
    with TestClient(app) as client:
        assert client.post("/flags/101/reviews", json=body).status_code == 201
        body.update(decision="confirmed", reason="Visible")
        assert client.post("/flags/101/reviews", json=body).status_code == 409
        flags = client.get("/recordings/23309").json()["flags"]
        assert flags[0]["review"]["decision"] == "uncertain"
        assert flags[1]["review"] is None
        assert client.post("/flags/102/reviews", json=body).status_code == 201
    with TestClient(app) as client:
        flags = client.get("/recordings/23309").json()["flags"]
        assert [flag["review"]["decision"] for flag in flags] == ["uncertain", "confirmed"]
        assert client.get("/recordings/88643").json()["flags"] == []


def test_rejections():
    with TestClient(app) as client:
        body = {"reviewer": "B", "reason": "Visible", "decision": "dismissed"}
        assert client.post("/flags/999/reviews", json=body).status_code == 404
        for invalid in [{"decision": "pending"}, {"reason": " "}, {"reviewer": ""}]:
            assert client.post("/flags/101/reviews", json=body | invalid).status_code == 422
        assert client.get("/recordings/999").status_code == 404
        assert all(not f["review"] for row in client.get("/recordings").json() for f in row["flags"])


def test_migration_preserves_unmapped_reviews():
    with closing(database.get_connection()) as conn, conn:
        conn.execute("CREATE TABLE reviews (recording_id INTEGER)")
        conn.execute("INSERT INTO reviews VALUES (23309)")
    with pytest.raises(RuntimeError):
        database.init_db()
    with closing(database.get_connection()) as conn:
        assert conn.execute("SELECT recording_id FROM reviews").fetchone()[0] == 23309
