# Architectural and Design Notes

## Python FastAPI Service (Briefings)

### Design Decisions
- **Separation of Concerns:** Emphasized a strong boundary between the API presentation layer (`routers/briefings.py`), the validation layer (Pydantic models in `schemas/briefing.py`), and the business logic (`services/briefing_service.py`). This allows tests to mock the database without executing API HTTP requests directly.
- **Repository Pattern abstraction:** Rather than doing full DB queries directly inside the route endpoints, utilizing `briefing_service.py` provides cleaner controller endpoints.
- **HTML Templating Strategy:** Using Jinja2 cleanly formats structured outputs (Points, Metrics, Risks) natively into raw HTML directly bypassing Python logic blocks for cleaner views.

### Schema Decisions
- Grouped `briefings` as a 1:Many structure matching specific tables (`briefing_points`, `briefing_risks`, `briefing_metrics`) directly. 
- Using standard relational data avoids overly expansive JSON blob columns, allowing for performant joins if later aggregating metrics.
- Defaulted everything to `datetime` rather than `timestamptz` out of strict adherence to prioritizing SQLite local environment consistency.

---

## TypeScript NestJS Service (Candidate Summaries)

### Design Decisions
- **Modularity:** Maintained strict isolation among domains by structuring code into granular feature modules (`QueueModule`, `LlmModule`, `CandidateModule`). 
- **In-Memory Queue over BullMQ (Redis):** Implemented an in-memory asynchronous poll-based worker queue (`SummaryProcessor` and `QueueService`). This significantly reduces deployment complexity and dependency overhead while satisfying the objective of demonstrating asynchronous background processing. 
- **LLM Abstraction (`SummarizationProvider`):** Abstracted interaction with the LLM API under an interface. This makes it trivial to swap Google Gemini (`GeminiSummarizationProvider`) for another model provider (OpenAI, Anthropic) or a `FakeSummarizationProvider` for integration testing.

### Schema Decisions
- Modeled `CandidateDocument` with a 1:1 relationship pointing to `CandidateSummary`.
- This separates the raw document inputs (fast ingestion) from the AI summarization pipeline status updates, keeping locking conflicts minimized while processing background jobs.
- Implemented foreign key constraints checking valid `SampleWorkspace` and `SampleCandidate` validation to guarantee that cross-tenant access is prevented (multitenancy separation).

---

## Suggested Improvements

1. **Redis-backed Queues (BullMQ/Celery):** Replacing the local memory array queue with a persistent worker cluster queue to guarantee fault tolerance and job retries across process restarts.
2. **Comprehensive Integration Testing:** Writing automated UI/API contract tests covering sad-path operations using `supertest` in NestJS or `httpx` in Python. 
3. **Database Migrations on Production:** Implementing proper Docker/Docker Compose files that handle starting up a Postgres instance automatically parsing TypeORM connection parameters securely via Kubernetes Secrets or AWS Secrets Manager.
4. **Enhanced Gemini Prompts:** Allowing configurable or chunked API queries when scanning larger PDFs directly extracted to text rather than risking standard prompt length token limits on a single pass.
