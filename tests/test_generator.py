import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator.generator import (
    get_density_factor, generate_bus_data, generate_stop_data, advance_bus_position
)


def test_density_rush_hour_morning():
    assert get_density_factor(7.0) == 1.0
    assert get_density_factor(8.9) == 1.0


def test_density_rush_hour_evening():
    assert get_density_factor(17.0) == 1.0
    assert get_density_factor(18.5) == 1.0


def test_density_night():
    assert get_density_factor(2.0) == 0.1
    assert get_density_factor(23.5) == 0.1


def test_density_normal_morning():
    assert get_density_factor(10.0) == 0.6


def test_density_quiet_afternoon():
    assert get_density_factor(15.0) == 0.5


def test_generate_bus_data_keys():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 1.7}
    data = generate_bus_data(bus, density=1.0, timestamp="2026-04-19T08:00:00Z")
    assert data["bus_id"] == "B1"
    assert data["route_id"] == "R1"
    assert data["timestamp"] == "2026-04-19T08:00:00Z"
    assert 0 <= data["passenger_count"] <= 50
    assert 0 <= data["speed_kmh"] <= 60
    assert "current_stop_index" in data
    assert "position" in data
    assert "eta_next_stop_min" in data


def test_generate_bus_data_current_stop_index():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 1.7}
    data = generate_bus_data(bus, density=1.0, timestamp="2026-04-19T08:00:00Z")
    assert data["current_stop_index"] == 1


def test_generate_bus_data_position_preserved():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 1.7}
    data = generate_bus_data(bus, density=1.0, timestamp="2026-04-19T08:00:00Z")
    assert abs(data["position"] - 1.7) < 0.001


def test_generate_stop_data_keys():
    stop = {"stop_id": "S1", "stop_name": "Merkez"}
    data = generate_stop_data(stop, density=1.0, timestamp="2026-04-19T08:00:00Z")
    assert data["stop_id"] == "S1"
    assert data["stop_name"] == "Merkez"
    assert 0 <= data["waiting_count"] <= 25
    assert data["timestamp"] == "2026-04-19T08:00:00Z"


def test_advance_bus_moves_forward():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 0.0, "stop_count": 4}
    result = advance_bus_position(bus, speed_multiplier=1, elapsed_seconds=10.0)
    assert result["position"] > 0.0


def test_advance_bus_wraps_at_end():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 2.95, "stop_count": 4}
    result = advance_bus_position(bus, speed_multiplier=60, elapsed_seconds=2.0)
    # route_length = 3, so position wraps back below 2.95
    assert result["position"] < 2.95


def test_advance_bus_does_not_mutate_input():
    bus = {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 0.5, "stop_count": 4}
    advance_bus_position(bus, speed_multiplier=1, elapsed_seconds=5.0)
    assert bus["position"] == 0.5
