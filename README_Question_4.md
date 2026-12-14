# CampusEats Order Status – Question 4

## Overview

This project compares two ways of delivering order-status updates in a CampusEats application:

1. **Polling:** The client sends a request to `/status` every 2 seconds.
2. **Server-Sent Events (SSE):** The client connects to `/stream` and receives status updates from the server.

The test simulator manages 50 orders. Their statuses cycle through:

`received → cooking → ready → received`

The cycle is used to generate repeated updates during load testing. It is a testing simulation; a real food-order workflow should not move an order backwards after it reaches `ready`.

## Project files

```text
Question_4/
├── main.py
├── locustfile_polling.py
├── locustfile_sse.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- FastAPI
- Uvicorn
- Locust

Install the dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
```

If activation is blocked in PowerShell, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate
```

## Run the FastAPI server

Open a terminal in the `Question_4` folder and run:

```powershell
uvicorn main:app --reload
```

The API will be available at:

- Home: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs

Keep this terminal running while performing the Locust tests.

## Test the endpoints

### 1. Polling endpoint

Open this URL or use Swagger:

```text
http://127.0.0.1:8000/status?order_id=1
```

It returns the current status and the time when that status was changed.

### 2. SSE endpoint

Open:

```text
http://127.0.0.1:8000/stream?order_id=1
```

This endpoint keeps the connection open and sends an event when the order status changes. This is expected behavior for an SSE stream.

Valid order IDs are from `1` to `50`.

## Load testing with Locust

Run each test in a **separate terminal**, while the FastAPI server remains running. Use the same host and test duration for both approaches.

### Polling tests

```powershell
locust -f locustfile_polling.py --host http://127.0.0.1:8000 --headless -u 50 -r 5 -t 60s
locust -f locustfile_polling.py --host http://127.0.0.1:8000 --headless -u 100 -r 5 -t 60s
locust -f locustfile_polling.py --host http://127.0.0.1:8000 --headless -u 200 -r 5 -t 60s
```

### SSE tests

```powershell
locust -f locustfile_sse.py --host http://127.0.0.1:8000 --headless -u 50 -r 5 -t 60s
locust -f locustfile_sse.py --host http://127.0.0.1:8000 --headless -u 100 -r 5 -t 60s
locust -f locustfile_sse.py --host http://127.0.0.1:8000 --headless -u 200 -r 5 -t 60s
```

- `-u` sets the number of simulated users.
- `-r` sets the user spawn rate (users per second).
- `-t` sets the test duration.

Run one test at a time so the results are not affected by another Locust test running simultaneously.

## Metrics to record

For every run, record:

- **Requests handled:** Total requests shown by Locust.
- **p95 response time:** The 95th-percentile response time.
- **Failures:** Failed requests or events.
- **Update staleness:** Time between a server status change and the client receiving that update.

For the SSE test, the `event staleness` custom statistic in the supplied Locust file is intended to measure update staleness. The `/stream` request's response time is the time for the stream request to finish, not the time for one status update.

For polling, use the time from a status change until the next poll observes it. If your current polling Locust file does not calculate this value, do not report ordinary `/status` response time as update staleness; state that staleness was not measured, or extend the test to measure it.

## Results table

Enter the actual values from your Locust output. Do not use estimated or made-up results.

| Method | Users | Requests handled | p95 response time (ms) | p95 update staleness (ms) | Failures |
|---|---:|---:|---:|---:|---:|
| Polling | 50 |  |  |  |  |
| Polling | 100 |  |  |  |  |
| Polling | 200 |  |  |  |  |
| SSE | 50 |  |  |  |  |
| SSE | 100 |  |  |  |  |
| SSE | 200 |  |  |  |  |

## Expected comparison

Polling repeatedly requests the server even when an order has not changed. This can increase the number of HTTP requests as the number of users grows. Its update delay depends on the polling interval; with a 2-second interval, a client may wait until its next poll to see a change.

SSE keeps a connection open and lets the server send updates when they occur. It can reduce repeated polling requests and deliver updates promptly, but many simultaneous open connections also consume server resources. The actual result must be determined from the Locust measurements on your machine.

## Screenshots to include in the assignment

Capture the Locust output for all six runs:

- Polling with 50, 100, and 200 users.
- SSE with 50, 100, and 200 users.

Also include a screenshot of the FastAPI Swagger page or endpoint test if required by your instructor.

## Conclusion

Compare the measured request count, p95 response time, p95 update staleness, and failures for polling and SSE at each user level. Explain which approach delivered updates more promptly and which handled the load more efficiently according to your actual results. Do not claim that one approach performed better unless your measurements support that conclusion.

## Limitations

- This is a small in-memory demonstration, not a production order-management system.
- Order data is lost when the server restarts.
- The simulator cycles statuses only to create repeated events for testing.
- The test uses one local server; results can differ on another machine or deployment.
