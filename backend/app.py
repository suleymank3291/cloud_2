import json
import boto3
from boto3.dynamodb.conditions import Key
from flask import Flask, jsonify, request, render_template
from decimal import Decimal

app = Flask(__name__)

AWS_REGION = "eu-west-1"
BUS_TABLE = "otobus-verileri"
STOP_TABLE = "durak-verileri"
BUS_IDS = ["B1", "B2", "B3", "B4", "B5", "B6"]
STOP_IDS = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13"]
VALID_SPEEDS = {0.5, 1, 2, 5, 10, 20, 50, 60}

_speed = 1


def _get_dynamodb():
    return boto3.resource("dynamodb", region_name=AWS_REGION)


class _DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


def _jsonify(data):
    return app.response_class(
        json.dumps(data, cls=_DecimalEncoder),
        mimetype="application/json"
    )


def get_latest_records(table_name: str, key_name: str, key_values: list) -> list:
    table = _get_dynamodb().Table(table_name)
    results = []
    for val in key_values:
        resp = table.query(
            KeyConditionExpression=Key(key_name).eq(val),
            Limit=1,
            ScanIndexForward=False,
        )
        if resp.get("Items"):
            results.append(resp["Items"][0])
    return results


@app.route("/api/buses")
def get_buses():
    return _jsonify(get_latest_records(BUS_TABLE, "bus_id", BUS_IDS))


@app.route("/api/stops")
def get_stops():
    return _jsonify(get_latest_records(STOP_TABLE, "stop_id", STOP_IDS))


@app.route("/api/speed")
def get_speed():
    return _jsonify({"speed": _speed})


@app.route("/api/set-speed", methods=["POST"])
def set_speed():
    global _speed
    data = request.get_json() or {}
    speed = data.get("speed")
    if speed not in VALID_SPEEDS:
        return _jsonify({"error": f"Speed must be one of {sorted(VALID_SPEEDS)}"}), 400
    _speed = speed
    return _jsonify({"speed": _speed})


@app.route("/api/sim-time")
def get_sim_time():
    buses = get_latest_records(BUS_TABLE, "bus_id", ["B1"])
    sim_time = buses[0].get("sim_time", "--:--") if buses else "--:--"
    return _jsonify({"sim_time": sim_time, "speed": _speed})


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
