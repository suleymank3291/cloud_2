import random
import math
from simulator.config import DENSITY_SCHEDULE


def get_density_factor(sim_hour: float) -> float:
    for start, end, factor in DENSITY_SCHEDULE:
        if start <= sim_hour < end:
            return factor
    return 0.1


def generate_bus_data(bus: dict, density: float, timestamp: str) -> dict:
    capacity = bus["capacity"]
    mean = capacity * density * 0.7
    std = max(capacity * 0.1, 1.0)
    passenger_count = int(random.gauss(mean, std))
    passenger_count = max(0, min(capacity, passenger_count))
    speed_kmh = random.randint(15, 55) if passenger_count > 0 else 0
    position = bus["position"]
    current_stop_index = int(position)
    fractional = position - current_stop_index
    eta_next_stop_min = round((1.0 - fractional) * 2.0, 1) if fractional > 0 else 2.0
    return {
        "bus_id": bus["bus_id"],
        "route_id": bus["route_id"],
        "passenger_count": passenger_count,
        "speed_kmh": speed_kmh,
        "current_stop_index": current_stop_index,
        "position": round(position, 3),
        "eta_next_stop_min": eta_next_stop_min,
        "timestamp": timestamp,
    }


def generate_stop_data(stop: dict, density: float, timestamp: str) -> dict:
    max_waiting = 25
    mean = max_waiting * density * 0.5
    waiting_count = int(random.gauss(mean, 3))
    waiting_count = max(0, min(max_waiting, waiting_count))
    return {
        "stop_id": stop["stop_id"],
        "stop_name": stop["stop_name"],
        "waiting_count": waiting_count,
        "timestamp": timestamp,
    }


def advance_bus_position(bus: dict, speed_multiplier: int, elapsed_seconds: float) -> dict:
    advance_rate = 0.02  # positions per real second at 1x
    stop_count = bus.get("stop_count", 4)
    route_length = stop_count - 1
    new_position = bus["position"] + advance_rate * speed_multiplier * elapsed_seconds
    if new_position >= route_length:
        new_position = new_position % route_length
    return {**bus, "position": new_position}
