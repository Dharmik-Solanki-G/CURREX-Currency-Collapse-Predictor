# CURREX — Currency Collapse Predictor

Real-time **currency crisis risk** dashboard with a **Bloomberg Terminal**–style UI: dense matrix, live FX spots, GDELT conflict signals, IMF/World Bank reserve stress, and **NVIDIA NIM** (`meta/llama-3.1-70b-instruct`) for scored narratives and drivers. Covers **50 currencies** with a pre-seeded **RUB 2022** backtest (see `CURREX_PRD.md`).

**Repository:** [github.com/Dharmik-Solanki-G/CURREX-Currency-Collapse-Predictor](https://github.com/Dharmik-Solanki-G/CURREX-Currency-Collapse-Predictor)

---

## Features

- **Backend:** FastAPI, SQLAlchemy (SQLite by default), APScheduler (30‑min refresh job).
- **AI:** NVIDIA NIM via OpenAI-compatible client (`base_url`: `https://integrate.api.nvidia.com/v1`).
- **Data (free tier):** GDELT, Yahoo Finance (`yfinance`), IMF / World Bank; FX spot fallback via [open.er-api.com](https://open.er-api.com) when Yahoo is unavailable.
- **Frontend:** React + Vite, Chart.js backtests, Three.js r128 radar (CDN), IBM Plex Mono terminal theme.
- **Docker:** `docker-compose up --build` (backend `:8000`, frontend `:3000`).

---

## Quick start (local)

### Prerequisites

- **Python 3.10+** (3.10 recommended for pinned deps)
- **Node.js 18+**
- **NVIDIA API key** from [NVIDIA Build](https://build.nvidia.com/explore/discover) (free tier ok)

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Unix: source .venv/bin/activate
pip install -r requirements.txt
copy ..\\.env.example ..\\backend\\.env   # or cp on Unix; edit NVIDIA_API_KEY
cd ..
python scripts/seed_db.py
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
copy ..\\.env.example .env   # set VITE_API_BASE_URL=http://localhost:8000
npm run dev
```

Open **http://localhost:3000**. Use **REFRESH LIVE DATA** in the header to run the full ingest + NVIDIA pipeline (can take several minutes for 50 currencies).

---

## Environment

Copy `.env.example` to `backend/.env` and `frontend/.env` and set at least:

| Variable | Purpose |
|----------|---------|
| `NVIDIA_API_KEY` | Required for NIM scoring |
| `DATABASE_URL` | Default `sqlite:///./currex.db` (paths relative to backend cwd) |
| `VITE_API_BASE_URL` | Frontend → API base URL |

Never commit real `.env` files.

---

## Docker

From repo root (Docker Desktop running):

```bash
docker compose up --build
```

- Frontend: http://localhost:3000  
- API: http://localhost:8000  
- Pass `NVIDIA_API_KEY` in your shell or a root `.env` file consumed by Compose.

---

## API (examples)

```bash
curl http://localhost:8000/api/health
curl http://localhost:8000/api/currencies
curl http://localhost:8000/api/signals/RUB
curl "http://localhost:8000/api/backtest/RUB?start=2022-01-01&end=2022-04-01"
```

---

## Project layout

```
currex/
├── backend/          # FastAPI app, services, routers, data JSON
├── frontend/         # Vite React app
├── scripts/          # seed_db.py
├── CURREX_PRD.md     # Full product / build specification
├── docker-compose.yml
└── README.md
```

---

## Author

**Dharmik Solanki** ([@debugging_dost](https://github.com/Dharmik-Solanki-G)) · Product spec: `CURREX_PRD.md`

---

## License

Specify your license here (e.g. MIT) when you publish.
