#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
CONDA_ENV="pee"
PYTHON="/home/niklas/miniforge3/envs/$CONDA_ENV/bin/python"

# Colour helpers
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log()  { echo -e "${GREEN}[PEE]${NC} $*"; }
warn() { echo -e "${YELLOW}[PEE]${NC} $*"; }
err()  { echo -e "${RED}[PEE]${NC} $*"; }

# ── PID tracking ──────────────────────────────────────────────────────────────
PIDS=()

cleanup() {
  echo ""
  log "Shutting down all services…"
  for pid in "${PIDS[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
  # Stop docker services
  if [[ "${DOCKER_STARTED:-0}" == "1" ]]; then
    log "Stopping Docker services…"
    docker compose -f "$BACKEND/docker-compose.yml" stop db redis 2>/dev/null || true
  fi
  log "Done."
}
trap cleanup INT TERM EXIT

# ── Preflight checks ──────────────────────────────────────────────────────────
log "Running preflight checks…"

if [[ ! -f "$PYTHON" ]]; then
  err "Conda env '$CONDA_ENV' not found at $PYTHON"
  err "Run: conda create -n $CONDA_ENV python=3.12 -y && pip install -e backend/[dev]"
  exit 1
fi

if [[ ! -d "$FRONTEND/node_modules" ]]; then
  warn "node_modules missing — running npm install…"
  npm install --prefix "$FRONTEND"
fi

if [[ ! -f "$BACKEND/.env" ]]; then
  warn ".env not found — copying from .env.example"
  cp "$BACKEND/.env.example" "$BACKEND/.env"
  warn "Edit $BACKEND/.env and add your ANTHROPIC_API_KEY before pricing runs will work."
fi

# ── Docker: Postgres + Redis ──────────────────────────────────────────────────
if command -v docker &>/dev/null && docker info &>/dev/null 2>&1; then
  log "Starting Postgres + Redis via Docker Compose…"
  docker compose -f "$BACKEND/docker-compose.yml" up -d db redis
  DOCKER_STARTED=1

  log "Waiting for Postgres to be healthy…"
  for i in $(seq 1 30); do
    if docker compose -f "$BACKEND/docker-compose.yml" exec -T db pg_isready -U pee &>/dev/null 2>&1; then
      log "Postgres ready."
      break
    fi
    sleep 1
  done

  log "Waiting for Redis to be healthy…"
  for i in $(seq 1 20); do
    if docker compose -f "$BACKEND/docker-compose.yml" exec -T redis redis-cli ping &>/dev/null 2>&1; then
      log "Redis ready."
      break
    fi
    sleep 1
  done
else
  warn "Docker not available — skipping Postgres/Redis startup."
  warn "Make sure Postgres and Redis are running and DATABASE_URL/REDIS_URL in .env are correct."
  DOCKER_STARTED=0
fi

# ── Alembic migrations ────────────────────────────────────────────────────────
log "Running database migrations…"
(cd "$BACKEND" && "$PYTHON" -m alembic upgrade head) || warn "Migrations failed — DB may not be reachable yet."

# ── Backend: FastAPI ──────────────────────────────────────────────────────────
log "Starting FastAPI backend on http://localhost:8000 …"
(cd "$BACKEND" && "$PYTHON" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload) &
PIDS+=($!)

# ── Backend: Celery worker ────────────────────────────────────────────────────
log "Starting Celery worker…"
(cd "$BACKEND" && "$PYTHON" -m celery -A app.worker.celery_app worker --loglevel=info --concurrency=4) &
PIDS+=($!)

# ── Frontend: Vite dev server ─────────────────────────────────────────────────
log "Starting Vite frontend on http://localhost:5173 …"
(cd "$FRONTEND" && npm run dev) &
PIDS+=($!)

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "  ${GREEN}▶ Frontend${NC}  http://localhost:5173"
echo -e "  ${GREEN}▶ Backend${NC}   http://localhost:8000"
echo -e "  ${GREEN}▶ API docs${NC}  http://localhost:8000/docs"
echo -e "  ${GREEN}▶ Admin${NC}     http://localhost:5173/admin"
echo ""
log "Press Ctrl+C to stop all services."

# Wait for any process to exit (keeps script alive)
wait
