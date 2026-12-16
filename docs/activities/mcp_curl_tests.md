# NEO Tracking & Threat Advisor – API and MCP Testing

## Starting the server

Open a terminal in the project folder and run:

```bash
python3 converter_streamable_http_server.py
```

The server should start at:

```text
http://127.0.0.1:8000
```

Keep this terminal running while performing the tests.

## 1. Check the REST API documentation

Open the following address in your browser:

```text
http://127.0.0.1:8000/docs
```

This should display the FastAPI Swagger documentation.

## 2. Test the current asteroid threats endpoint

Open a second terminal and run:

```bash
curl -i http://127.0.0.1:8000/api/threats/current
```

This endpoint retrieves asteroid close-approach information for the current date from NASA NeoWs.

A successful response should return HTTP 200 and JSON data.

If NASA cannot be reached or returns an error, the endpoint may return HTTP 502.

## 3. Test the asteroid alert webhook

Run:

```bash
curl -i -X POST "http://127.0.0.1:8000/api/webhook/alert" \
  -H "Content-Type: application/json" \
  -d '{
    "asteroid_id": "example-123",
    "message": "Test asteroid alert",
    "potentially_hazardous": true,
    "miss_distance_km": 500000
  }'
```

The endpoint should acknowledge the alert and return the submitted information.

Note: This endpoint receives and acknowledges alerts. It does not send an external notification.

## 4. Test the MCP Streamable HTTP connection

The MCP endpoint is:

```text
http://127.0.0.1:8000/mcp
```

Use MCP Inspector to test the connection.

1. Keep the Python server running.
2. Open MCP Inspector.
3. Select Streamable HTTP as the transport.
4. Enter:

   `http://127.0.0.1:8000/mcp`

5. Connect to the server.
6. Open the Tools section.

The expected tools are:

- `check_asteroid_hazard`
- `calculate_impact_probability`

The expected resources and prompts should also be listed if their registrations are successful.

## 5. Test the MCP tools

### check_asteroid_hazard

Example argument:

```json
{
  "date_range": "2026-11-09"
}
```

This tool retrieves asteroid close-approach information for the supplied date.

### calculate_impact_probability

Example argument:

```json
{
  "asteroid_id": "99942"
}
```

This tool looks up published impact-risk information from NASA/JPL CNEOS Sentry.

A missing Sentry record does not mean the asteroid has zero impact probability.

## 6. Troubleshooting

### Curl reports a blank argument

Check that every `-H` option has a header value.

Do not use shell variables such as `$ACCEPT` or `$PROTO` unless you have defined them first.

### The MCP endpoint returns 404

Check that:

- The Python server is running.
- The server is using port 8000.
- The MCP application is mounted correctly.
- MCP Inspector is using the Streamable HTTP transport.
- The address is `http://127.0.0.1:8000/mcp`.

### The NASA API returns an error

Check that the `NASA_API_KEY` setting in `.env` is correct and that the API is reachable.

### The server cannot start

Install the project dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Then restart the server.

## 7. Log files

The project stores server logs in:

```text
logs/mcp_log_streamable_http.log
```

To monitor the log on macOS, run:

```bash
tail -f logs/mcp_log_streamable_http.log
```
