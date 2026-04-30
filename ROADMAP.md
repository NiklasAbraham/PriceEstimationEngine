# PEE — Price Estimation Engine: Build Roadmap

## Overview

PEE is a real-time AI pricing intelligence platform for consumer electronics. A user types a plain-English description of a device; PEE queries live market data across multiple channels and returns a credible price distribution with a 90-day forward forecast.

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Frontend framework | React 18 + TypeScript + Vite | Fast HMR, strong typing, modern defaults |
| Styling | TailwindCSS (dark theme) | Matches design; utility-first |
| State management | Zustand | Lightweight, no boilerplate |
| Data fetching | React Query + Axios | Caching, pagination, retry |
| Real-time updates | Native `EventSource` (SSE) | One-way pipeline progress; simpler than WebSockets |
| Charts | Recharts | Good TypeScript support, composable |
| Backend framework | Python 3.12 + FastAPI | Async-native, fast, Pydantic v2 integration |
| Job queue | Celery + Redis | Async pipeline execution, task durability |
| Database | PostgreSQL 16 + SQLAlchemy async | Relational, generated columns, JSONB |
| Migrations | Alembic | Standard SQLAlchemy migration tool |
| AI / NLP | Anthropic SDK (`claude-sonnet-4-6`) | Parsing, planning, FMV computation |
| Forecasting | scipy + statsmodels + numpy | Lognormal distribution fitting, 90-day Holt-Winters |

---

## Folder Structure

```
PriceEstimationEngine/
├── ROADMAP.md               ← this file
├── README.md
├── backend/                 ← Python FastAPI backend
└── frontend/                ← React TypeScript frontend
```

---

## Phase 1 — Infrastructure & Skeleton (Days 1–3)

**Goal:** All services boot; health checks pass; dev environment is one command.

### Backend
- [ ] `docker-compose.yml` — PostgreSQL 16, Redis 7, backend service, celery-worker service
- [ ] `Dockerfile` — multi-stage build; slim runtime image
- [ ] `pyproject.toml` — all Python dependencies declared
- [ ] `.env.example` — every required env var documented with placeholder
- [ ] `app/config.py` — Pydantic `BaseSettings` reading from `.env`
- [ ] `app/main.py` — FastAPI factory; CORS; lifespan opens/validates DB
- [ ] `app/db/session.py` — async SQLAlchemy engine + `AsyncSessionLocal`
- [ ] `app/api/health.py` — `GET /health` → `{"status":"ok","db":"ok","redis":"ok"}`
- [ ] `app/worker/celery_app.py` — Celery with Redis broker + Redis result backend

### Frontend
- [ ] Vite + React + TypeScript scaffold
- [ ] TailwindCSS configured with dark palette (`bg #0f0f11`, card `#17171c`, accent `#6366f1`)
- [ ] `vite.config.ts` — dev proxy `/api` → `localhost:8000`
- [ ] `src/api/client.ts` — Axios instance with `VITE_API_BASE_URL`
- [ ] Empty `PricerPage` and `AdminPage` shells

**Verification:** `docker-compose up` → all 4 services healthy → `GET /health` returns OK.

---

## Phase 2 — Database Schema & Migrations (Days 3–5)

**Goal:** All tables live in Postgres; Alembic can generate future migrations automatically.

### Tables

| Table | Purpose |
|---|---|
| `pricing_runs` | One row per user request; anchor for everything |
| `pipeline_stages` | One row per stage per run; tracks timing + token usage |
| `product_profiles` | Normalized product attributes extracted from free text |
| `price_results` | Distribution percentiles + 90-day forecast output |
| `price_samples` | Raw price data points collected from each market channel |

### Key design decisions
- `pricing_runs.total_duration_s` is a **generated column** — no manual calculation needed for admin queries.
- `product_profiles` uses individual columns (not a JSON blob) so admin can filter by `product`, `condition`, etc.
- `price_samples` keeps every raw data point with `is_outlier` flag — supports re-fusing later without re-fetching.
- `TIMESTAMPTZ` everywhere — all datetimes in UTC.

### Tasks
- [ ] All 5 SQLAlchemy models in `app/db/models/`
- [ ] Alembic `env.py` imports all models for auto-detection
- [ ] `alembic revision --autogenerate` initial migration
- [ ] All Pydantic v2 schemas in `app/schemas/` with `ConfigDict(from_attributes=True)`

**Verification:** `alembic upgrade head` creates all tables; seed script inserts and reads a test row.

---

## Phase 3 — SSE Infrastructure & Pipeline Skeleton (Days 5–8)

**Goal:** End-to-end flow works with placeholder pipeline steps; browser sees real-time stage events.

### Architecture

```
Browser                    FastAPI                 Redis pub/sub          Celery worker
  │                           │                         │                      │
  │── POST /runs ────────────►│                         │                      │
  │◄─ 202 {run_id} ───────────│                         │                      │
  │                           │── run_pipeline.delay ──►│──────────────────────►│
  │── GET /runs/{id}/stream ──►│                         │                      │
  │                           │── subscribe sse:{id} ──►│                      │
  │                           │                         │◄── publish events ───│
  │◄── SSE events ────────────│◄── get_message ─────────│                      │
```

### SSE event types

```
stage_update   {stage, status: started|completed|error, duration_s?, ts}
profile_ready  {profile, auto_corrections, value_drivers, missing_details}
price_ready    {result: {p10..p90, grade_a/b/c_fmv, forecast_points}}
run_completed  {run_id, total_duration_s}
run_error      {run_id, error, stage}
```

### Critical implementation details
- `X-Accel-Buffering: no` header in FastAPI response — required or Nginx buffers the stream.
- Keepalive comment (`": keepalive\n\n"`) every 15 s — prevents proxy timeout kills.
- Celery tasks are **synchronous** — wrap async pipeline stages with `asyncio.run()` inside the task.
- Close `EventSource` on `run_completed` or `run_error` — never leave connections open forever.

### Tasks
- [ ] `app/services/sse_publisher.py` — Redis pub/sub wrapper: `publish(run_id, event)`, `subscribe(run_id)`
- [ ] `POST /api/v1/runs` → create row → `run_pricing_pipeline.delay(run_id, query, region)` → 202
- [ ] `GET /api/v1/runs/{id}/stream` → `StreamingResponse` with SSE keepalive loop
- [ ] `app/worker/tasks.py` — skeleton Celery task publishing placeholder stage events
- [ ] `src/hooks/useSSE.ts` — `EventSource` hook with named event dispatch + auto-close
- [ ] Frontend spinner renders current stage name in real time

**Verification:** `curl -N /api/v1/runs/{id}/stream` shows `stage_update` events; browser spinner cycles through stage names.

---

## Phase 4 — Claude Agents: Analyzer + Planner (Days 8–13)

**Goal:** Stages 1 and 3 fully functional; Claude extracts a structured product profile from free text.

### Analyzer Agent (Stage 1)

Claude receives the raw query and must call the `extract_product_profile` tool — no plain text response. System prompt contains **vocabulary tables** per product family (e.g. iPhone 15 Pro color canonical names). The system prompt is **prompt-cached** (`cache_control: {"type": "ephemeral"}`) — saves ~1.5 s and significant cost on repeated requests.

Auto-correction example:
```
Input:  "iPhone 15 pro black, battery 80% health, 1000 cycles"
Output: color: "Black Titanium"  ← auto-corrected from "black"
        auto_corrections: [{field: "color", original: "black",
                            corrected: "Black Titanium",
                            reason: "Apple's canonical name for the black iPhone 15 Pro"}]
```

### Planner Agent (Stage 3)

Given the normalized `ProductProfile`, Claude calls `select_evidence_channels` to return which marketplaces to query. Channel selection rules:
- Smartphones → always eBay + Swappa; add Amazon if unlocked and < 18 months old
- Laptops → eBay + Amazon + BackMarket
- Cameras → eBay only
- Audio → eBay + Amazon

### `base_agent.py` responsibilities
- Uses `AsyncAnthropic` client (never sync inside async pipeline)
- Runs the tool-use loop: call → check `stop_reason == "tool_use"` → extract → append `tool_result` → repeat
- Retries on `anthropic.APIStatusError` with `status_code in (429, 529)` — exponential backoff: 1 s, 2 s, 4 s, max 3 attempts
- Logs `usage.input_tokens`, `usage.output_tokens`, `usage.cache_read_input_tokens` to `pipeline_stages.token_usage_json`

### Tasks
- [ ] `app/agents/base_agent.py` — tool-use loop, retry, token logging
- [ ] `app/agents/analyzer_agent.py` — `extract_product_profile` tool with full vocabulary system prompt
- [ ] `app/agents/planner_agent.py` — `select_evidence_channels` tool
- [ ] `app/pipeline/stage_analyzing.py` + `stage_planning.py` wired into orchestrator
- [ ] Frontend: `ProductProfileCard`, `AutoCorrectionBanner`, `MissingDetailsBanner`, `ValueDriversGrid`

**Verification:** Query "iphone 15 pro black 256gb 1000 cycles battery 80%" → profile card appears with auto-correction banner.

---

## Phase 5 — Market Integrations & Dispatching (Days 13–19)

**Goal:** Stages 2 and 4 live; real price samples collected from eBay (and stubbed others).

### Integration interface

```python
class BaseIntegration(ABC):
    async def search(
        self, profile: ProductProfile, max_results: int = 50
    ) -> list[PriceSampleData]: ...
```

### Data sources

| Source | API / Method | Notes |
|---|---|---|
| eBay | Finding API `findCompletedItems` | `SoldItemsOnly=true` → actual transaction prices, not asks |
| Amazon | SP-API `CatalogItems` + `ProductPricing` | Buybox price + offer count; high-end anchor |
| Swappa | httpx scraper + BeautifulSoup4 | 1 req/s rate limit; fallback only |
| BackMarket | httpx scraper + BeautifulSoup4 | Skews to refurbished Grade B/C |

### Source weights (used in fusing)

| Source | Weight | Reason |
|---|---|---|
| eBay completed (sold) | 1.0 | Best signal — actual transaction |
| Swappa | 0.8 | Peer-to-peer, condition-graded |
| BackMarket | 0.7 | Refurb marketplace, narrower condition range |
| Amazon | 0.6 | Skews high; MSRP anchor |

### Redis price cache

Cache key: `price_cache:{product_slug}:{storage_gb}:{condition}` · TTL: 6 hours

On cache hit, skip Dispatching entirely and jump straight to Fusing.

### Tasks
- [ ] `app/integrations/base_integration.py` — abstract interface + `PriceSampleData` dataclass
- [ ] `app/integrations/ebay_integration.py` — eBay Finding API with sold-items filter
- [ ] `app/integrations/amazon_integration.py` — SP-API integration (requires seller credentials)
- [ ] `app/integrations/swappa_scraper.py` — httpx + BS4, rate-limited
- [ ] `app/integrations/backmarket_scraper.py` — httpx + BS4, rate-limited
- [ ] `app/pipeline/stage_dispatching.py` — `asyncio.gather(*tasks, return_exceptions=True)`
- [ ] `app/services/price_cache.py` — Redis get/set with 6h TTL
- [ ] `app/pipeline/stage_price_lookup.py` — cache-first lookup

**Verification:** Query a real iPhone model → eBay samples appear in `price_samples` table.

---

## Phase 6 — Fusing & Forecasting (Days 19–22)

**Goal:** Stage 5 produces a full `PriceResult`; price card and charts render in frontend.

### Fusing pipeline

```
1. Collect all price_samples for run_id
2. Separate sold_price (weight ×3) from listed_price (weight ×1)
3. Apply source weights (eBay=1.0, Swappa=0.8, BackMarket=0.7, Amazon=0.6)
4. IQR outlier removal: remove prices outside [Q1 - 1.5×IQR, Q3 + 1.5×IQR]
5. Fit scipy lognorm distribution → P10, P25, P50, P75, P90
6. Run pricing_analyst_agent → Grade A/B/C FMV adjustments
7. Run trend.py → 90-day Holt-Winters forecast with CI band
8. Write PriceResult row → publish price_ready SSE event → publish run_completed
```

### Confidence levels

| Sample count (post-outlier-removal) | Confidence |
|---|---|
| < 5 | low |
| 5–19 | medium |
| ≥ 20 | high |

### Pricing Analyst Agent

Claude receives the distribution summary and `ProductProfile` and calls `compute_grade_fmv`. The grading rubric is embedded in the system prompt:
- **Grade A** — minimal wear, all functions, unlocked → adds ~15% over median
- **Grade B** — light scratches, fully functional → at/near median
- **Grade C** — visible damage, locked, or repaired → subtracts ~30% from median

### Tasks
- [ ] `app/pipeline/stage_fusing.py` — full fusing pipeline
- [ ] `app/forecasting/distribution.py` — `scipy.stats.lognorm.fit()` wrapper
- [ ] `app/forecasting/trend.py` — Holt-Winters with flat fallback if < 14 days data
- [ ] `app/agents/pricing_analyst_agent.py` — `compute_grade_fmv` tool
- [ ] Frontend: `PriceResultCard`, `PriceDistributionChart` (Recharts area + P10/P50/P90 lines), `ForecastChart` (line + CI band)

**Verification:** Full end-to-end query returns price distribution card; 90-day chart renders.

---

## Phase 7 — Admin Dashboard (Days 22–26)

**Goal:** Internal ops dashboard matches the admin panel seen in screenshots.

### Endpoints

| Method | Path | Returns |
|---|---|---|
| `GET` | `/api/v1/admin/runs?page&limit&status&search` | Paginated run list |
| `GET` | `/api/v1/admin/runs/{id}` | Full detail: stages + token usage + profile + result |
| `GET` | `/api/v1/admin/metrics` | `{total_runs, success_rate, avg_duration_s, runs_last_24h}` |

All `/admin/*` routes require `Authorization: Bearer {ADMIN_API_KEY}`.

### Frontend components

- `RunsTable` — paginated table: UUID, description, status badge, region, timestamp, duration
- `RunDetailDrawer` — slide-over panel (matches screenshot 2)
- `StageDurationBar` — proportional horizontal bar per stage; widths = `stage.duration_s / total_duration_s`
- `TokenUsageRow` — input / output / cache-read tokens per Claude stage
- `MetricsBar` — total runs · success rate · avg duration

### Tasks
- [ ] `app/api/v1/admin.py` — all 3 admin endpoints with Bearer auth dependency
- [ ] `RunsTable`, `RunDetailDrawer`, `StageDurationBar`, `TokenUsageRow`, `MetricsBar` components
- [ ] `useAdminRuns` + `useAdminMetrics` React Query hooks

**Verification:** `/admin` page shows run list; click a row → drawer opens with stage timing bar.

---

## Phase 8 — Polish & Production Hardening (Days 26–35)

**Goal:** Production-ready: rate-limited, monitored, containerized, nginx-proxied.

### Backend
- [ ] `slowapi` rate limiting: 10 req/min per IP on `POST /runs`
- [ ] Sentry SDK in FastAPI app + Celery worker
- [ ] `ANTHROPIC_API_KEY` loaded from Docker secret / `.env` (gitignored)
- [ ] Celery: `--concurrency=4`, `task_acks_late=True`, `task_reject_on_worker_lost=True`
- [ ] Nginx config: `/api/` → FastAPI; `/` → static build; `proxy_buffering off` for SSE route

### Frontend
- [ ] `PriceDistributionChart` — lognormal PDF area chart with P10/P50/P90 reference lines + grade FMV markers
- [ ] `ForecastChart` — historical line + dashed projection + shaded CI band
- [ ] Production Vite build with `VITE_API_BASE_URL` set to backend URL
- [ ] All responsive breakpoints checked

### Repo
- [ ] `CLAUDE.md` at repo root — architecture summary for AI-assisted development
- [ ] `.github/workflows/ci.yml` — lint + pytest on push

---

## API Contract Summary

### REST

```
POST   /api/v1/runs                       202  {run_id, status, created_at}
GET    /api/v1/runs/{id}/stream           SSE  text/event-stream
GET    /api/v1/runs/{id}                  200  full PricingRunRead
GET    /api/v1/admin/runs                 200  paginated list
GET    /api/v1/admin/runs/{id}            200  full admin detail
GET    /api/v1/admin/metrics              200  aggregate stats
GET    /health                            200  {status, db, redis}
```

### SSE events

```
stage_update   → {stage, status: started|completed|error, duration_s?, ts}
profile_ready  → {profile, auto_corrections, value_drivers, missing_details}
price_ready    → {result: {p10, p25, p50, p75, p90, grade_a/b/c_fmv, forecast_points}}
run_completed  → {run_id, total_duration_s}
run_error      → {run_id, error, stage}
```

---

## Critical Implementation Gotchas

| Gotcha | Fix |
|---|---|
| Nginx buffers SSE | Set `X-Accel-Buffering: no` in FastAPI **and** `proxy_buffering off` in Nginx location block |
| Celery + asyncio | Celery tasks are sync; wrap async stages with `asyncio.run()` inside the task |
| Claude prompt costs | Cache the analyzer system prompt with `cache_control: {"type": "ephemeral"}` — saves ~1.5 s and cost per call |
| Claude overload | Retry on `status_code in (429, 529)` with 1 s / 2 s / 4 s backoff |
| Sparse data false confidence | If cleaned samples < 5 after outlier removal → `confidence = "low"` |
| eBay listing vs sold price | Use `findCompletedItems` + `SoldItemsOnly=true` — listing prices are not market prices |
| Timezone bugs | `TIMESTAMPTZ` everywhere, all comparisons in UTC |
| Admin route exposure | Bearer token from `ADMIN_API_KEY` env var on all `/admin/*` routes |
