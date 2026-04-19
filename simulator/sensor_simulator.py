import asyncio
import json
import copy
import time
import aiohttp
import websockets
from datetime import datetime, timedelta
from simulator.config import ROUTES, STOPS, BUSES
from simulator.generator import (
    get_density_factor, generate_bus_data, generate_stop_data, advance_bus_position
)

FLASK_API_URL = "http://localhost:5000"

_buses = [
    {**b, "stop_count": len(ROUTES[b["route_id"]]["stops"])}
    for b in copy.deepcopy(BUSES)
]
_sim_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)
_last_real_time = time.time()
_connected_clients: set = set()


async def get_speed() -> int:
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{FLASK_API_URL}/api/speed",
                timeout=aiohttp.ClientTimeout(total=1)
            ) as resp:
                data = await resp.json()
                return int(data.get("speed", 1))
    except Exception:
        return 1


async def broadcast_loop():
    global _buses, _sim_time, _last_real_time, _connected_clients
    while True:
        current_real = time.time()
        elapsed = current_real - _last_real_time
        _last_real_time = current_real

        speed = await get_speed()
        _sim_time += timedelta(seconds=elapsed * speed)
        sim_hour = _sim_time.hour + _sim_time.minute / 60.0
        density = get_density_factor(sim_hour)

        _buses = [advance_bus_position(b, speed, elapsed) for b in _buses]

        timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        bus_data = [generate_bus_data(b, density, timestamp) for b in _buses]
        stop_data = [generate_stop_data(s, density, timestamp) for s in STOPS.values()]

        payload = json.dumps({
            "timestamp": timestamp,
            "sim_time": _sim_time.strftime("%H:%M"),
            "buses": bus_data,
            "stops": stop_data,
        })

        dead = set()
        for ws in _connected_clients.copy():
            try:
                await ws.send(payload)
            except Exception:
                dead.add(ws)
        _connected_clients -= dead

        await asyncio.sleep(1.0)


async def handler(websocket):
    _connected_clients.add(websocket)
    try:
        await websocket.wait_closed()
    finally:
        _connected_clients.discard(websocket)


async def main():
    asyncio.create_task(broadcast_loop())
    async with websockets.serve(handler, "localhost", 8765):
        print("WebSocket server running on ws://localhost:8765")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
