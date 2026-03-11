# Backend Engineering Take-Home Assessment

This repository contains two backend services implemented for the assessment:

1. **Python Service** (`python-service`): A FastAPI application for generating Briefing Reports from HTML templates.
2. **TypeScript Service** (`ts-service`): A NestJS application that ingests Candidate Documents and generates intelligent summaries via the Gemini LLM API in a background queue.

## Setup Instructions

### Environment Variables
Both services utilize `.env` files for configuration. 

**For python-service:**
A `.env` config file is already handled gracefully. It defaults to the local SQLite database (`sqlite:///./dev.db`). 

**For ts-service:**
Create or modify the `.env` file in the `ts-service/` directory and ensure you provide a valid Gemini API key:
```env
PORT=3000
DATABASE_URL=sqlite://dev.sqlite
NODE_ENV=development
GEMINI_API_KEY=AIzaSyB-... # <-- MUST BE YOUR GEMINI API KEY
```

> [!NOTE]
> The current implementation uses the `gemini-2.5-flash` model as configured in the starter code.

## How to Run Migrations

### Python Service (FastAPI)
The Python service uses **Alembic** alongside SQLAlchemy.
1. Navigate to `python-service/`
2. Install dependencies: `pip install -r requirements.txt`
3. Run migrations:
```bash
python run_migrations.py
```
*(This script has been updated to support executing the raw SQL UP migrations into the configured SQLite database.)*

### TypeScript Service (NestJS)
The TypeScript service uses **TypeORM**.
1. Navigate to `ts-service/`
2. Install dependencies: `npm install`
3. Run migrations:
```bash
npm run typeorm migration:run -d src/config/typeorm.config.ts
# Alternatively:
npx typeorm-ts-node-commonjs migration:run -d src/config/typeorm.config.ts
```
*(Optionally, use the included `seed.py` file script to insert dummy workspace/candidate data for testing).*

## How to Run Both Services

### Python Service
```bash
cd python-service
# Standard FastAPI uvicorn runner
uvicorn app.main:app --reload --port 8000
```
The API is available at `http://localhost:8000`. Swagger UI docs are at `http://localhost:8000/docs`.

### TypeScript Service
```bash
cd ts-service
# NestJS watcher
npm run start:dev
```
The API is available at `http://localhost:3000`.

## How to Run Tests

### Python Service
Run the automated test suite using `pytest`.
```bash
cd python-service
pytest tests/
```

### TypeScript Service
Run the automated unit test suite using Jest.
```bash
cd ts-service
npm run test
```
(A basic integration and unit test suite can run via `npm test` and `npm run test:e2e` if endpoints are mapped.)

## Assumptions & Tradeoffs

-   **Development Database:** I used **SQLite** across both projects (as authorized by the instructions for local development) for maximum portability instead of spinning up `PostgreSQL`. Consequently, `timestamptz` datatypes in migrations and queries were properly converted safely to `datetime` mapping logic during migrations.
-   **Model Generation in NestJS:** The NestJS TS Service integrates directly with `@google/generative-ai` using `gemini-2.0-flash` natively to get the lowest latency structured text generation for summaries.
-   **In-Memory Queue:** For the TypeScript service, a lightweight `QueueService` utilizing memory sets was used rather than spinning up Redis + BullMQ. It accurately mirrors delayed asynchronous offline execution while keeping the local setup trivial.

## Manual Verification (PowerShell)

### Python Service (FastAPI)
```powershell
# Create with Metrics
$json = @{
    companyName = "Acme Holdings"
    ticker = "ACME"
    sector = "Industrial"
    analystName = "Jane Doe"
    summary = "Acme is stable."
    recommendation = "Hold"
    keyPoints = @("Point 1", "Point 2")
    risks = @("Risk 1")
    metrics = @(
        @{ name = "Revenue Growth"; value = "18%" },
        @{ name = "Operating Margin"; value = "22.4%" }
    )
} | ConvertTo-Json -Depth 5
$create_resp = Invoke-RestMethod -Uri http://localhost:8000/briefings/ -Method POST -ContentType "application/json" -Body $json

# Get
Invoke-RestMethod -Uri "http://localhost:8000/briefings/$($create_resp.id)" -Method GET

# Generate Report
Invoke-RestMethod -Uri "http://localhost:8000/briefings/$($create_resp.id)/generate" -Method POST

# View HTML
Invoke-RestMethod -Uri "http://localhost:8000/briefings/$($create_resp.id)/html" -Method GET
```

### TypeScript Service (NestJS)
```powershell
# Note: Ensure you use valid Candidate/Workspace IDs (e.g., "1") from the database
$headers = @{ "x-user-id" = "user-1"; "x-workspace-id" = "1" }

# Create Document (Now supports direct URLs!)
$docJson = @{
    candidateId = "1"
    documentUrl = "https://adedamola.online/my_cv.pdf"
    documentType = "resume"
} | ConvertTo-Json
$docResp = Invoke-RestMethod -Uri http://localhost:3000/candidates/documents -Method POST -ContentType "application/json" -Headers $headers -Body $docJson

# Summarize (Async)
$sumJson = @{ documentId = $docResp.id } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:3000/candidates/summarize -Method POST -ContentType "application/json" -Headers $headers -Body $sumJson

# Get Summary (Wait ~10s for Gemini)
Invoke-RestMethod -Uri "http://localhost:3000/candidates/summaries/$($docResp.id)" -Method GET -Headers $headers | ConvertTo-Json -Depth 5
```

---
See [NOTES.md](./NOTES.md) for more in-depth discussion of design and schema decisions.