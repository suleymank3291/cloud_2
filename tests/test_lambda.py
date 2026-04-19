import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lambda_fn"))

import json
import base64
from unittest.mock import patch, MagicMock
from decimal import Decimal


def make_kinesis_event(payload: dict) -> dict:
    encoded = base64.b64encode(json.dumps(payload).encode()).decode()
    return {"Records": [{"kinesis": {"data": encoded}}]}


SAMPLE_PAYLOAD = {
    "timestamp": "2026-04-19T08:00:00Z",
    "sim_time": "08:00",
    "buses": [{
        "bus_id": "B1",
        "route_id": "R1",
        "passenger_count": 30,
        "speed_kmh": 40,
        "eta_next_stop_min": 1.5,
        "current_stop_index": 1,
        "position": 1.5,
        "timestamp": "2026-04-19T08:00:00Z",
    }],
    "stops": [{
        "stop_id": "S1",
        "stop_name": "Merkez",
        "waiting_count": 8,
        "timestamp": "2026-04-19T08:00:00Z",
    }],
}


def _make_mock_dynamodb(previous_items=None):
    mock_boto3 = MagicMock()
    mock_db = MagicMock()
    mock_boto3.resource.return_value = mock_db
    mock_table = MagicMock()
    mock_db.Table.return_value = mock_table
    mock_table.query.return_value = {"Items": previous_items or []}
    return mock_boto3, mock_table


def test_handler_writes_bus_record():
    event = make_kinesis_event(SAMPLE_PAYLOAD)
    mock_boto3, mock_table = _make_mock_dynamodb()
    with patch("lambda_handler.boto3", mock_boto3):
        import lambda_handler
        lambda_handler.handler(event, None)
    put_items = [c.kwargs["Item"] for c in mock_table.put_item.call_args_list]
    bus_items = [i for i in put_items if i.get("bus_id") == "B1"]
    assert len(bus_items) == 1


def test_handler_writes_stop_record():
    event = make_kinesis_event(SAMPLE_PAYLOAD)
    mock_boto3, mock_table = _make_mock_dynamodb()
    with patch("lambda_handler.boto3", mock_boto3):
        import lambda_handler
        lambda_handler.handler(event, None)
    put_items = [c.kwargs["Item"] for c in mock_table.put_item.call_args_list]
    stop_items = [i for i in put_items if i.get("stop_id") == "S1"]
    assert len(stop_items) == 1


def test_change_pct_zero_when_no_previous():
    event = make_kinesis_event(SAMPLE_PAYLOAD)
    mock_boto3, mock_table = _make_mock_dynamodb(previous_items=[])
    with patch("lambda_handler.boto3", mock_boto3):
        import lambda_handler
        lambda_handler.handler(event, None)
    put_items = [c.kwargs["Item"] for c in mock_table.put_item.call_args_list]
    bus_item = next(i for i in put_items if i.get("bus_id") == "B1")
    assert float(bus_item["passenger_change_pct"]) == 0.0


def test_change_pct_calculated_with_previous():
    event = make_kinesis_event(SAMPLE_PAYLOAD)
    # previous record had 20 passengers, now 30 → +50%
    mock_boto3, mock_table = _make_mock_dynamodb(
        previous_items=[{"passenger_count": 20}]
    )
    with patch("lambda_handler.boto3", mock_boto3):
        import lambda_handler
        lambda_handler.handler(event, None)
    put_items = [c.kwargs["Item"] for c in mock_table.put_item.call_args_list]
    bus_item = next(i for i in put_items if i.get("bus_id") == "B1")
    assert float(bus_item["passenger_change_pct"]) == 50.0


def test_bus_record_includes_sim_time():
    event = make_kinesis_event(SAMPLE_PAYLOAD)
    mock_boto3, mock_table = _make_mock_dynamodb()
    with patch("lambda_handler.boto3", mock_boto3):
        import lambda_handler
        lambda_handler.handler(event, None)
    put_items = [c.kwargs["Item"] for c in mock_table.put_item.call_args_list]
    bus_item = next(i for i in put_items if i.get("bus_id") == "B1")
    assert bus_item["sim_time"] == "08:00"
