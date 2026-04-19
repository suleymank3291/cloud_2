import asyncio
import json
import boto3
import websockets

WEBSOCKET_URL = "ws://localhost:8765"
SQS_QUEUE_NAME = "otobus-queue"
AWS_REGION = "eu-west-1"

sqs = boto3.client("sqs", region_name=AWS_REGION)


async def produce():
    print(f"Connecting to {WEBSOCKET_URL}...")
    queue_url = sqs.get_queue_url(QueueName=SQS_QUEUE_NAME)["QueueUrl"]
    async with websockets.connect(WEBSOCKET_URL) as ws:
        print("Connected. Sending to SQS...")
        async for message in ws:
            data = json.loads(message)
            sqs.send_message(
                QueueUrl=queue_url,
                MessageBody=message
            )
            bus_count = len(data.get("buses", []))
            stop_count = len(data.get("stops", []))
            print(f"[{data.get('sim_time', '?')}] → SQS: {bus_count} otobüs, {stop_count} durak")


if __name__ == "__main__":
    asyncio.run(produce())
