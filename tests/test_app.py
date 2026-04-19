import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

import pytest
from unittest.mock import patch


@pytest.fixture(autouse=True)
def reset_speed():
    """Reset speed to 1 before each test."""
    import app as app_module
    app_module._speed = 1
    yield
    app_module._speed = 1


@pytest.fixture
def client():
    from app import app
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_get_speed_default(client):
    resp = client.get("/api/speed")
    assert resp.status_code == 200
    assert resp.get_json()["speed"] == 1


def test_set_speed_to_10(client):
    client.post("/api/set-speed", json={"speed": 10})
    resp = client.get("/api/speed")
    assert resp.get_json()["speed"] == 10


def test_set_speed_to_60(client):
    client.post("/api/set-speed", json={"speed": 60})
    resp = client.get("/api/speed")
    assert resp.get_json()["speed"] == 60


def test_set_speed_invalid_rejected(client):
    resp = client.post("/api/set-speed", json={"speed": 5})
    assert resp.status_code == 400


def test_get_buses_returns_list(client):
    mock_record = {
        "bus_id": "B1", "timestamp": "2026-04-19T08:00:00Z",
        "route_id": "R1", "passenger_count": 30, "speed_kmh": 40,
        "eta_next_stop_min": "1.5", "current_stop_index": 1,
        "position": "1.5", "passenger_change_pct": "5.0", "sim_time": "08:00",
    }
    with patch("app.get_latest_records", return_value=[mock_record]):
        resp = client.get("/api/buses")
        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, list)
        assert data[0]["bus_id"] == "B1"


def test_get_stops_returns_list(client):
    mock_record = {
        "stop_id": "S1", "timestamp": "2026-04-19T08:00:00Z",
        "stop_name": "Merkez", "waiting_count": 8,
    }
    with patch("app.get_latest_records", return_value=[mock_record]):
        resp = client.get("/api/stops")
        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, list)
        assert data[0]["stop_id"] == "S1"


def test_get_sim_time_returns_speed_and_time(client):
    mock_bus = {"sim_time": "08:32"}
    with patch("app.get_latest_records", return_value=[mock_bus]):
        resp = client.get("/api/sim-time")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "sim_time" in data
        assert "speed" in data
