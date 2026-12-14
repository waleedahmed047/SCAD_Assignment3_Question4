
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import asyncio
import json
import time

app = FastAPI(title="CampusEats Order Status")

states = ["received", "cooking", "ready"]
orders = {
    i: {"status": "received", "changed_at": time.time()}
    for i in range(1, 51)
}

async def simulator():
    while True:
        await asyncio.sleep(1)
        for order in orders.values():
            current = states.index(order["status"])
            order["status"] = states[(current + 1) % 3]
            order["changed_at"] = time.time()

@app.on_event("startup")
async def start_simulator():
    asyncio.create_task(simulator())

@app.get("/")
def home():
    return {"message": "CampusEats API is running"}

@app.get("/status")
def get_status(order_id: int = 1):
    if order_id not in orders:
        return {"error": "Order not found"}
    return {"order_id": order_id, **orders[order_id]}

@app.get("/stream")
async def stream(order_id: int = 1):
    async def events():
        previous = None
        while order_id in orders:
            order = orders[order_id]
            if order["status"] != previous:
                previous = order["status"]
                data = {"order_id": order_id, **order}
                yield f"data: {json.dumps(data)}\n\n"
            await asyncio.sleep(0.2)

    return StreamingResponse(
        events(),
        media_type="text/event-stream"
    )
