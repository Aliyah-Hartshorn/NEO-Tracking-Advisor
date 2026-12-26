# NEO Tracking & Threat Advisor

## 1. Project Overview

The **NEO Tracking & Threat Advisor** is a Python-based application designed to retrieve, analyse and present information about Near-Earth Objects (NEOs), particularly asteroids that make close approaches to Earth.

The project uses NASA's Near Earth Object Web Service (NeoWs) and NASA/JPL's Centre for Near-Earth Object Studies (CNEOS) Sentry API to retrieve asteroid tracking information and published impact-risk data.

The application combines the Model Context Protocol (MCP) with a REST API, allowing asteroid information to be accessed through MCP-compatible clients and standard HTTP requests.

The main purpose of the application is to help users understand asteroid close approaches, estimated sizes, relative velocities, miss distances and potentially hazardous classifications.

The project acts as a space-monitoring and information assistant, presenting technical asteroid data in a structured and understandable format.

**Important:** An asteroid classified as potentially hazardous is not necessarily on a collision course with Earth. The application reports information provided by NASA and JPL and does not independently predict asteroid impacts.

---

## 2. Project Objectives

The main objectives of the project are to:

- Retrieve asteroid close-approach information from NASA NeoWs.
- Identify asteroids classified as potentially hazardous.
- Display asteroid measurements, including estimated diameter, relative velocity and miss distance.
- Retrieve published impact-risk information from NASA/JPL CNEOS Sentry.
- Provide asteroid information through MCP tools and resources.
- Generate structured asteroid summaries using MCP prompts.
- Provide REST API endpoints for retrieving current asteroid information and receiving alert data.
- Handle API connection errors, invalid input and missing asteroid records.
- Organise returned information into structured JSON responses.
- Provide a foundation for AI-assisted interpretation of asteroid tracking information.

---

## 3. Technologies and Dependencies

The project uses the following technologies and Python libraries.

| Technology | Purpose |
|---|---|
| Python | Main programming language. |
| FastMCP | Creates and manages MCP tools, resources and prompts. |
| FastAPI | Provides REST API functionality. |
| Uvicorn | Runs the FastAPI application. |
| HTTPX | Sends HTTP requests to external APIs. |
| python-dotenv | Loads environment variables from the `.env` file. |
| Google Gemini (`google-genai`) | Generates natural-language explanations of MCP tool results. |
| NASA NeoWs | Provides Near-Earth Object and close-approach information. |
| NASA/JPL CNEOS Sentry | Provides published asteroid impact-risk information. |

---

## 4. External API Integration

### 4.1 NASA Near Earth Object Web Service (NeoWs)

NASA NeoWs provides information about asteroids and other Near-Earth Objects.

The project uses the asteroid feed endpoint to retrieve close-approach information for selected dates.

**API base URL:**

`https://api.nasa.gov/neo/rest/v1`

The application retrieves information including:

- Asteroid identification number.
- Asteroid name.
- Estimated minimum and maximum diameter.
- Close-approach date.
- Relative velocity.
- Miss distance from Earth.
- Potentially hazardous classification.

### 4.2 NASA/JPL CNEOS Sentry

The CNEOS Sentry API provides published information about asteroids with identified potential future Earth impact risks.

**API endpoint:**

`https://ssd-api.jpl.nasa.gov/sentry.api`

The project uses this service to look up available impact-risk information for a specified asteroid designation.

Information may include:

- Asteroid designation and name.
- Published impact probability.
- Number of potential impacts.
- Estimated impact energy.

The application reports the information returned by Sentry rather than independently calculating impact probabilities.

---

## 5. Project Structure

The project is organised into separate folders and Python files to make the application easier to maintain and develop.

```text
NEO-Tracking-Threat-Advisor/
│
├── .vscode/
│   ├── launch.json
│   └── mcp.json
│
├── docs/
│   ├── activities/
│   ├── responses/
│   └── log_archive/
│
├── mcp_prompts/
│   └── converter_prompts.py
│
├── mcp_resources/
│   └── converter_resources.py
│
├── mcp_tools/
│   ├── converter_tools.py
│   └── threat_routes.py
│
├── utils/
│   ├── nasa_api.py
│   └── logging_utils.py
│
├── .env
├── .gitignore
├── requirements.txt
├── converter_stdio_server.py
├── converter_streamable_http_server.py
├── gemini_http_server.py
├── simulated_gemini_client.py
└── README.md
```

### Main File Descriptions

| File | Responsibility |
|---|---|
| `converter_stdio_server.py` | Configures the MCP server using STDIO transport. |
| `converter_streamable_http_server.py` | Configures the MCP server using Streamable HTTP transport. |
| `mcp_tools/converter_tools.py` | Contains the asteroid hazard and impact probability tools. |
| `mcp_tools/threat_routes.py` | Contains the REST API routes `GET /api/threats/current` and `POST /api/webhook/alert`. |
| `gemini_http_server.py` | FastAPI application that calls an MCP tool and asks Gemini to explain the result. |
| `simulated_gemini_client.py` | Helper functions for validating requests, calling the MCP server and generating Gemini explanations. |
| `mcp_resources/converter_resources.py` | Contains resources for accessing asteroid information. |
| `mcp_prompts/converter_prompts.py` | Contains prompts for generating planetary defence advisories and astronomy summaries. |
| `utils/nasa_api.py` | Contains reusable functions for communicating with NASA APIs. |
| `utils/logging_utils.py` | Provides logging functionality from the original project structure. |
| `.env` | Stores environment configuration, including the NASA and Gemini API keys. |
| `.gitignore` | Specifies files and folders that should not be committed to Git. |
| `requirements.txt` | Lists the Python dependencies required by the project. |
| `README.md` | Provides project documentation and setup instructions, including the Gemini integration. |

---

## 6. MCP Tools

The application provides two main MCP tools.

### 6.1 check_asteroid_hazard

This tool retrieves asteroid close-approach information from NASA NeoWs.

It accepts a date or date range in the following formats:

- `2026-11-02`
- `2026-11-02 to 2026-11-05`

The tool returns:

- Asteroid ID and name.
- Close-approach date.
- Potentially hazardous classification.
- Estimated diameter.
- Relative velocity.
- Miss distance.

The function validates the supplied dates before making the NASA API request.

The requested date range cannot exceed seven days.

### 6.2 calculate_impact_probability

This tool looks up published asteroid impact-risk information using NASA/JPL CNEOS Sentry.

It accepts an asteroid ID or designation and attempts to retrieve a matching record.

The response may include:

- Asteroid designation.
- Asteroid name.
- Published impact probability.
- Number of potential impacts.
- Estimated impact energy.
- Original Sentry record.

If no matching record is returned, the tool provides an explanatory message.

A missing record must not be interpreted as a zero impact probability.

---

## 7. MCP Resources

The project includes resources that allow MCP clients to access asteroid information in a structured format.

### 7.1 space://asteroids/closest-today

This resource provides information about the closest asteroid approaches for the current date.

It allows an MCP client to access close-approach information without manually constructing an API request.

### 7.2 space://asteroids/hazardous

This resource provides information about asteroids identified as potentially hazardous.

It allows users to review asteroid records that have been assigned this classification.

---

## 8. MCP Prompts

The project includes two prompts to help users understand asteroid information.

### 8.1 planetary_defense_advisory

This prompt generates a structured planetary defence advisory using supplied asteroid information.

The advisory can include:

- Executive summary.
- Asteroid identification and measurements.
- Hazard assessment.
- Published impact-risk information, if available.
- Recommendations and missing information.

The prompt organises technical asteroid information into a structured report.

### 8.2 astronomy_enthusiast_summary

This prompt produces an accessible summary for astronomy enthusiasts.

It explains asteroid information using simpler language and covers:

- Asteroid overview.
- Close-approach information.
- Interesting facts.
- Hazard classification.
- Final summary.

Both prompts are designed to avoid inventing asteroid measurements or impact probabilities.

---

## 9. REST API Functionality

The project also provides REST API functionality through FastAPI.

### 9.1 GET /api/threats/current

Retrieves asteroid close-approach information for the current date.

**Method:** GET

**Endpoint:**

`http://127.0.0.1:8000/api/threats/current`

Example request:

```bash
curl http://127.0.0.1:8000/api/threats/current
```

The response contains asteroid information retrieved from NASA NeoWs, including close-approach dates, estimated diameters, velocities and miss distances.

### 9.2 POST /api/webhook/alert

Accepts asteroid alert information through a POST request.

**Method:** POST

**Endpoint:**

`http://127.0.0.1:8000/api/webhook/alert`

Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/webhook/alert \
-H "Content-Type: application/json" \
-d '{
    "asteroid_id": "543211",
    "message": "Example asteroid close-approach alert.",
    "potentially_hazardous": true,
    "miss_distance_km": 6850000.0
}'
```

Example response:

```json
{
    "status": "received",
    "alert": {
        "asteroid_id": "543211",
        "message": "Example asteroid close-approach alert.",
        "potentially_hazardous": true,
        "miss_distance_km": 6850000.0
    },
    "message": "Alert payload received. No external notification was sent by this endpoint."
}
```

**Note:** The current webhook implementation receives and acknowledges alert data. It does not send external notifications such as emails or SMS messages.

---

## 10. Installation and Setup

Follow these steps to prepare the project.

### Step 1: Clone the repository

Clone the project from GitHub:

```bash
git clone https://github.com/NM-TAFE/dip-ai-restapi-at2-20146588-AliyahHartshorn.git
```

Navigate into the project directory:

```bash
cd dip-ai-restapi-at2-20146588-AliyahHartshorn
```

### Step 2: Create a virtual environment

Create a Python virtual environment:

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create or update the `.env` file in the root project directory.

Example:

```env
NASA_API_KEY=DEMO_KEY
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
MCP_SERVER_URL=http://127.0.0.1:8000/mcp
```

Replace `DEMO_KEY` with your own NASA API key if you have one.

`GEMINI_API_KEY` is required only for the Gemini integration (see Section 12). `GEMINI_MODEL` and `MCP_SERVER_URL` are optional and default to the values shown above.

NASA API keys can be requested through:

https://api.nasa.gov/

Do not upload private API keys or other secrets to a public GitHub repository.

---

## 11. Running the Application

The project supports two MCP server transport options and a REST API.

### 11.1 Running the STDIO MCP server

Activate the virtual environment and run:

```bash
python3 converter_stdio_server.py
```

This starts the MCP server using STDIO transport.

STDIO is commonly used when an MCP client launches and communicates with a local server process.

### 11.2 Running the Streamable HTTP MCP server

Run:

```bash
python3 converter_streamable_http_server.py
```

The server is configured to run using Uvicorn.

The development server address is:

`http://127.0.0.1:8000`

The MCP endpoint is intended to be:

`http://127.0.0.1:8000/mcp`

The exact connection and testing requirements depend on the MCP client and server configuration.

### 11.3 Accessing REST API documentation

When the FastAPI application is running, open:

`http://127.0.0.1:8000/docs`

This provides interactive Swagger documentation for the available REST API endpoints.

---

## 12. Gemini Integration

This integration connects Google Gemini to the existing NEO Tracking & Threat Advisor MCP server.

The Gemini application calls an asteroid MCP tool, then sends the returned data to Gemini for a natural-language explanation.

### 12.1 Features

- Google Gemini API integration.
- MCP server communication.
- Asteroid hazard checking.
- Input validation.
- Error handling.
- Health checking.
- Natural-language explanations of MCP tool results.

### 12.2 Running the Gemini application

Install the required packages (if not already installed):

```bash
python3 -m pip install -r requirements.txt
```

Add `GEMINI_API_KEY` to the `.env` file (see Section 10, Step 4).

First, start the MCP server in one terminal:

```bash
python3 converter_streamable_http_server.py
```

Then open a second terminal, activate the virtual environment and start the Gemini application from the project root:

```bash
source .venv/bin/activate
python3 -m uvicorn gemini_http_server:app --host 127.0.0.1 --port 8001 --reload
```

The API documentation is available at:

`http://127.0.0.1:8001/docs`

### 12.3 Gemini application endpoints

| Endpoint | Purpose |
|---|---|
| `GET /` | Displays application information. |
| `GET /health` | Checks application status and configuration. |
| `POST /explain` | Executes an asteroid MCP tool and asks Gemini to explain the returned information. |

### 12.4 Example request

```json
{
    "question": "Which asteroids are closest to Earth on this date?",
    "tool_name": "check_asteroid_hazard",
    "tool_arguments": {
        "date_range": "2026-11-02"
    }
}
```

The supported tools are:

| Tool | Required arguments |
|---|---|
| `check_asteroid_hazard` | `date_range` (a date such as `2026-11-02`, or `2026-11-02 to 2026-11-05`) |
| `calculate_impact_probability` | `asteroid_id` (an asteroid ID or designation) |

### 12.5 Security considerations

- Keep API keys in environment variables.
- Do not commit `.env` files to GitHub.
- Validate incoming requests.
- Do not expose the development API publicly without authentication and HTTPS.
- Do not treat a hazardous classification as confirmation of an asteroid impact.

### 12.6 Limitations

Gemini explains the information returned by the MCP server. It does not independently verify NASA data or calculate new impact probabilities.

---

## 13. JSON Response Examples

The project includes JSON response examples in the `docs/responses/` directory.

These files demonstrate the expected response structures for different application scenarios.

| File | Purpose |
|---|---|
| `check_asteroid_hazard_success.json` | Example successful asteroid hazard check. |
| `calculate_impact_probability_found.json` | Example where a matching Sentry record is found. |
| `calculate_impact_probability_not_found.json` | Example where no matching Sentry record is returned. |
| `current_threats_success.json` | Example response from the current threats REST endpoint. |
| `alert_webhook_received.json` | Example successful alert webhook acknowledgement. |
| `api_error_502.json` | Example external API connection error. |
| `invalid_date_range_error.json` | Example invalid date range response. |

These files are illustrative examples for documentation and testing.

The asteroid IDs, names and numerical measurements in the sample success responses are not live NASA observations.

---

## 14. Error Handling and Validation

The project includes error handling to improve reliability when communicating with external services.

### API connection errors

If the application cannot contact an external API, an error is raised with information about the connection failure.

### HTTP errors

If an external API returns an unsuccessful HTTP status, the application reports the returned status and a portion of the response.

### Invalid JSON

If an API response cannot be decoded as JSON, an error is raised.

### Invalid date input

The asteroid hazard tool checks that dates use the `YYYY-MM-DD` format.

### Invalid date range

The tool prevents the end date from being earlier than the start date and restricts the requested range to a maximum of seven days.

### Missing Sentry records

If no matching asteroid record is found, the impact probability tool returns an explanatory message instead of treating the result as a zero probability.

---

## 15. Logging and Documentation

The project retains a separate logging utility and documentation folders to help organise development and supporting information.

The `docs/activities/` directory can contain development activities and supporting project documentation.

The `docs/responses/` directory contains JSON response examples for the MCP tools and REST API.

The `docs/log_archive/` directory can be used to retain archived log files and supporting records.

The README provides an overview of the project structure, setup process and application functionality.

---

## 16. Project Limitations

There are several limitations to consider:

- Asteroid information depends on the availability and accuracy of external NASA/JPL services.
- NASA API requests may fail because of network issues or API restrictions.
- The NASA NeoWs feed supports a maximum seven-day date range per request.
- The application retrieves published impact-risk information rather than independently calculating impact probabilities.
- A potentially hazardous classification does not confirm that an asteroid will collide with Earth.
- The alert webhook currently acknowledges received data but does not send external notifications.
- The JSON response examples are documentation fixtures and do not represent guaranteed live API results.
- The project does not replace official NASA or JPL monitoring and assessment services.

---

## 17. Future Improvements

Possible improvements for future development include:

- Creating a graphical dashboard to display asteroid close approaches.
- Adding asteroid search functionality by name or identification number.
- Providing visual comparisons of asteroid sizes and miss distances.
- Adding automated monitoring for newly published impact-risk records.
- Implementing email or SMS notifications for selected alert conditions.
- Adding automated tests for API functions, MCP tools and REST endpoints.
- Improving error responses and validation across the REST API.
- Adding more detailed logging and monitoring functionality.

---

## 18. Conclusion

The NEO Tracking & Threat Advisor combines NASA asteroid data, MCP functionality and REST API services into one Python-based application.

By using NASA NeoWs and NASA/JPL CNEOS Sentry, the application can retrieve asteroid close-approach information and published impact-risk records.

The MCP tools, resources and prompts provide different ways for users and compatible AI clients to access and understand the information, while the REST API makes selected functionality available through standard HTTP requests.

The project demonstrates the use of external APIs, Python development, MCP server implementation, REST API development, JSON data handling, configuration management and error handling.
---

# Version 2 additions

Version 2 extends the existing application without removing the original MCP
primitives or REST endpoints. The additions below are implemented in this
repository; physical GlowBit output still requires the correct driver adapter
for the exact Matrix hardware revision.

## Version 2 REST endpoints

| Method and path | Purpose |
|---|---|
| `GET /api/asteroids/closest` | Today's approaches ordered by miss distance. |
| `GET /api/asteroids/hazardous` | Today's NeoWs objects flagged as potentially hazardous. |
| `GET /api/asteroids/{asteroid_id}` | Full NeoWs record for one asteroid. |
| `GET /api/monitoring/status` | Application-defined summary of today's monitoring data. |
| `GET /api/device/status` | Compact status payload for the Raspberry Pi client. |

A `potentially_hazardous` flag is NASA's classification and is not a prediction
that an impact will occur. The application's `normal` and `attention` display
states are presentation labels, not official NASA risk categories.

## Version 2 MCP additions

### Tools

- `get_asteroid_details(asteroid_id)` – retrieves one asteroid's NeoWs record.
- `get_upcoming_approaches(days=7)` – retrieves approaches for one to seven days.
- `get_monitoring_status()` – returns the application's daily monitoring summary.

### Resources

- `space://asteroids/upcoming` – next seven days of close approaches.
- `space://asteroids/monitoring-status` – current application monitoring summary.

### Prompts

- `raspberry_pi_status_summary` – prepares a short factual message for an LED display.
- `daily_asteroid_report` – prepares a daily report from supplied asteroid data.

The original two tools, two resources and two prompts remain registered.

## Raspberry Pi client

The Pi client is in `raspberry_pi/neo_glowbit_client.py`. It reads the REST API's
`/api/device/status` endpoint and can run in console mode before the LED matrix
is installed. It uses a five-minute polling interval by default.

Run in console mode:

```bash
python -m raspberry_pi.neo_glowbit_client --api-url http://127.0.0.1:8000
```

For a deployed REST API, replace the URL:

```bash
python -m raspberry_pi.neo_glowbit_client --api-url https://YOUR-MCP-SERVICE.onrender.com
```

The `--hardware` option is intentionally not ready until
`raspberry_pi/glowbit_adapter.py` is configured against the installed Pimoroni
GlowBit library and the exact Matrix revision. Do not use that option yet.

## Version 2 configuration

Copy `.env.example` to `.env` and replace the Gemini key with your own key.
Never commit `.env` or publish API keys. The example file is safe to commit
because it contains placeholders only.

## Version 2 tests

Install the project requirements and pytest, then run:

```bash
python -m pip install -r requirements.txt pytest
python -m pytest -q
```

The included tests cover offline data normalization and Raspberry Pi message
formatting. They do not replace live NASA API, Gemini, Render, MCP Inspector or
physical GlowBit hardware tests.

## Suggested Version 2 test sequence

1. Start the Streamable HTTP service and confirm `/health` and `/docs`.
2. Test the original and new MCP tools, resources and prompts in MCP Inspector.
3. Test each Version 2 REST endpoint in `/docs` or with `curl`.
4. Start the Gemini service and test `/explain` with each supported tool.
5. Run the Raspberry Pi client in console mode against the local REST API.
6. Configure and test the GlowBit driver only after the hardware is available.
7. Deploy the MCP/REST service before deploying the Gemini service; update
   `MCP_SERVER_URL` to the deployed MCP endpoint.

## Version 2 limitations

- The status summary is based on a live NeoWs request when called; it is not a
  continuously running background monitor or a stored history.
- The webhook still acknowledges receipt only; it does not send email, SMS or
  other external notifications.
- The Raspberry Pi client currently has a console fallback. The exact GlowBit
  adapter has not been verified against connected hardware.
- Sentry impact-risk data remains a separate lookup and is not inferred from
  NeoWs close-approach or potentially-hazardous fields.
