import json
import base64
import boto3
from boto3.dynamodb.conditions import Key
from decimal import Decimal

AWS_REGION = "eu-west-1"
BUS_TABLE = "otobus-verileri"
STOP_TABLE = "durak-verileri"


def _get_dynamodb():
    return boto3.resource("dynamodb", region_name=AWS_REGION)


def _get_previous_passenger_count(bus_id: str) -> float | None:
    table = _get_dynamodb().Table(BUS_TABLE)
    response = table.query(
        KeyConditionExpression=Key("bus_id").eq(bus_id),
        Limit=1,
        ScanIndexForward=False,
    )
    items = response.get("Items", [])
    if items:
        return float(items[0].get("passenger_count", 0))
    return None


def _change_pct(new_count: int, old_count: float | None) -> float:
    if old_count is None or old_count == 0:
        return 0.0
    return round((new_count - old_count) / old_count * 100, 2)


def handler(event, context):
    dynamodb = _get_dynamodb()
    bus_table = dynamodb.Table(BUS_TABLE)
    stop_table = dynamodb.Table(STOP_TABLE)

    for record in event["Records"]:
        if "kinesis" in record:
            raw = base64.b64decode(record["kinesis"]["data"]).decode("utf-8")
        elif "body" in record:
            raw = record["body"]
        else:
            continue
        payload = json.loads(raw)
        sim_time = payload.get("sim_time", "")

        for bus in payload.get("buses", []):
            prev = _get_previous_passenger_count(bus["bus_id"])
            change_pct = _change_pct(bus["passenger_count"], prev)
            bus_table.put_item(Item={
                "bus_id": bus["bus_id"],
                "timestamp": bus["timestamp"],
                "route_id": bus["route_id"],
                "passenger_count": bus["passenger_count"],
                "speed_kmh": bus["speed_kmh"],
                "eta_next_stop_min": Decimal(str(bus["eta_next_stop_min"])),
                "current_stop_index": bus["current_stop_index"],
                "position": Decimal(str(bus["position"])),
                "passenger_change_pct": Decimal(str(change_pct)),
                "sim_time": sim_time,
            })

        for stop in payload.get("stops", []):
            stop_table.put_item(Item={
                "stop_id": stop["stop_id"],
                "timestamp": stop["timestamp"],
                "stop_name": stop["stop_name"],
                "waiting_count": stop["waiting_count"],
            })
