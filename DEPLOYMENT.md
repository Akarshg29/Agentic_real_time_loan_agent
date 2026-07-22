# Backend deployment (Railway / any Docker host)

FastAPI + Playwright (headed Chromium) + noVNC, all in one container behind nginx.
The live browser the agent fills is viewable at `/vnc/vnc.html`.

## Prerequisites (your own accounts)
- A container host (Railway is the easiest; any Docker host or Google Cloud Run works too)
- A PostgreSQL database (Railway's Postgres plugin is the simplest option)
- A Gemini API key (https://aistudio.google.com/apikey) for the `/ws` voice/chat path

## Steps (Railway dashboard)
1. **New Project** → **Deploy from GitHub repo** → select this repository (branch `main`).
   Railway auto-detects the `Dockerfile` (see `railway.json`, healthcheck `/health`).
2. In the same project, **New → Database → PostgreSQL**.
3. Open the backend service → **Variables** → add the variables below.
4. Deploy. When green, grab the public domain (Settings → Networking → Generate Domain).
5. Set the **frontend's** backend WebSocket URL to `wss://<this-domain>/ws`, and set this
   service's `FORM_URL` to `https://<frontend-domain>/loan-application`, then redeploy both.

## Environment variables
Reference the Postgres plugin with Railway's `${{Postgres.*}}` syntax:

| Variable | Value |
|---|---|
| `USE_VERTEX_AI` | `false` |
| `GEMINI_API_KEY` | your Gemini API key |
| `GEMINI_DEFAULT_MODEL` | `gemini-live-2.5-flash-native-audio` |
| `GEMINI_TEXT_CHAT_MODEL` | `gemini-2.0-flash` |
| `GEMINI_FALLBACK_TEXT_MODEL` | `gemini-live-2.5-flash` |
| `GEMINI_DEFAULT_VOICE` | `Leda` |
| `DEFAULT_OUTPUT_MODE` | `audio` |
| `DB_HOST` | `${{Postgres.PGHOST}}` |
| `DB_PORT` | `${{Postgres.PGPORT}}` |
| `DB_USER` | `${{Postgres.PGUSER}}` |
| `DB_PASSWORD` | `${{Postgres.PGPASSWORD}}` |
| `DB_NAME` | `${{Postgres.PGDATABASE}}` |
| `SMS_PROVIDER` | `mock`  (OTP is a client-side mock in the demo — no real SMS needed) |
| `FORM_URL` | `https://<frontend-domain>/loan-application` |
| `PROXY_UPSTREAM_URL` | *(optional)* upstream base URL for the `/api-proxy/*` CORS proxy |

See `.env.example` / `run-env.example.yaml` for the full list.

## Notes / gotchas
- **Memory:** Chromium is heavy. Give the service **≥ 2 GB RAM**; concurrent sessions are
  capped and idle browsers are reaped after 1 hour.
- **noVNC live view:** `https://<domain>/vnc/vnc.html`. The demo relies on this to show the
  form being filled in real time.
- **DB init is non-fatal:** if Postgres isn't reachable the app still boots (DB-backed
  application save just won't work). If table creation fails, confirm the `DB_*` vars above.
- Endpoints: `/ws` (Gemini live voice/chat), `/agent/*` (external agent tool calls),
  `/api-proxy/*` (optional CORS proxy), `/api/loan/*`, `/health`, `/docs`.
- Secrets live only in your host's environment variables — never commit `.env` or
  `run-env.yaml` (both are gitignored).
