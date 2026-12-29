from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Event

import pytest
from fastapi.testclient import TestClient

import database
import main

ANALYZE = "/recordings/23309/analyze"
REVIEW = {"decision": "uncertain", "reason": "Occluded", "reviewer": "Test"}


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "temporary.sqlite")
    monkeypatch.setattr(database, "MODE", "analysis")


def test_existing_demo_preserves_flags_and_review(monkeypatch):
    monkeypatch.setattr(database, "MODE", "demo")
    database.init_db()
    database.insert_review(101, **REVIEW)
    # Recreate the pre-analysis schema without touching the actual demo.
    with closing(database.get_connection()) as conn, conn:
        conn.execute("ALTER TABLE recordings DROP COLUMN processing_status")

    for _ in range(2):
        with TestClient(main.app) as client:
            assert client.post(ANALYZE).status_code == 409
            row = client.get("/recordings/23309").json()
            assert [(f["id"], f["timestamp"]) for f in row["flags"]] == [(101, 18), (102, 35)]
            assert row["flags"][0]["review"]["decision"] == "uncertain"
            assert row["flags"][1]["review"] is None


def test_analyze_once_and_preserve_review(monkeypatch):
    with TestClient(main.app) as client:
        assert client.get("/recordings/23309").json()["flags"] == []
        row = client.post(ANALYZE).json()
        assert row["processing_status"] == "completed"
        assert [f["timestamp"] for f in row["flags"]] == [18, 36]
        assert all(f["source"] == "Simulated Inference" for f in row["flags"])
        endpoint = f"/flags/{row['flags'][0]['id']}/reviews"
        assert client.post(endpoint, json=REVIEW).status_code == 201

    def unexpected_call(_):
        pytest.fail("Completed analysis ran again")

    monkeypatch.setattr(main.inference_service, "predict", unexpected_call)
    with TestClient(main.app) as client:
        flags = client.post(ANALYZE).json()["flags"]
        assert [f["id"] for f in flags] == [f["id"] for f in row["flags"]]
        assert flags[0]["review"]["decision"] == "uncertain"
        assert flags[1]["review"] is None
        assert client.post(endpoint, json=REVIEW).status_code == 409


def test_empty_missing_and_retry(monkeypatch):
    with TestClient(main.app) as client:
        assert client.post("/recordings/99999/analyze").status_code == 404
        empty = client.post("/recordings/88643/analyze").json()
        assert empty["processing_status"] == "completed" and empty["flags"] == []
        endpoint = "/recordings/37761/analyze"
        assert client.post(endpoint).status_code == 500
        assert client.get("/recordings/37761").json()["processing_status"] == "failed"
        monkeypatch.setattr(main.inference_service, "predict", lambda _: [])
        assert client.post(endpoint).json()["processing_status"] == "completed"


def test_overlapping_request_cannot_claim_same_recording(monkeypatch):
    entered, release = Event(), Event()
    predict = main.inference_service.predict

    def delayed(recording_id):
        entered.set()
        assert release.wait(5)
        return predict(recording_id)

    monkeypatch.setattr(main.inference_service, "predict", delayed)
    with TestClient(main.app) as client, ThreadPoolExecutor(1) as pool:
        first = pool.submit(client.post, ANALYZE)
        try:
            assert entered.wait(5)
            assert client.post(ANALYZE).status_code == 409
        finally:
            release.set()
        assert len(first.result().json()["flags"]) == 2


def test_failed_second_insert_rolls_back_both_flags():
    with TestClient(main.app) as client:
        with closing(database.get_connection()) as conn, conn:
            conn.execute("""
                CREATE TRIGGER fail_second BEFORE INSERT ON flags
                WHEN NEW.timestamp = 36
                BEGIN SELECT RAISE(ABORT, 'test failure'); END
            """)
        assert client.post(ANALYZE).status_code == 500
        row = client.get("/recordings/23309").json()
        assert row["flags"] == [] and row["processing_status"] == "failed"
        with closing(database.get_connection()) as conn, conn:
            conn.execute("DROP TRIGGER fail_second")
        assert len(client.post(ANALYZE).json()["flags"]) == 2
