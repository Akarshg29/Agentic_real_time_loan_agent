# 🤖 AI Form-Filling Agent — Backend

A production-ready **FastAPI** backend that pairs **Google Gemini Live API** (real-time voice + text) with **Playwright** browser automation to build a conversational agent that fills out a multi-step web form on the user's behalf — while you watch the browser do it live over noVNC.

The user talks (or types); the agent understands, validates and normalizes the input, and drives a real Chromium browser to complete a 5-step loan-application form step by step.

---

## ✨ What it does

- **Conversational form filling** — a voice/text agent collects information turn-by-turn and fills the form for the user.
- **Real Chromium, watchable live** — the agent controls a headed browser inside the container; you can watch every keystroke and click at `/vnc/vnc.html` (noVNC).
- **Two interaction modes over one WebSocket**
  - `talk` — native-audio voice conversation (Gemini Live API), with input/output transcription.
  - `chat` — text-only conversation with reliable function calling.
- **Smart input handling (driven by the system prompt)**
  - Amounts: `"1 lakh"` → `100000`, `"5 lakh"` → `500000`
  - Dates: `"31 july 2003"` → `2003-07-31`
  - Auto-corrects common misspellings (e.g. `"Madhaya Pradesh"` → `"Madhya Pradesh"`)
  - Validates PAN, phone, email and pincode formats before submitting
  - Understands many Indian languages (Hindi, Tamil, Telugu, Bengali, …) and always replies in English
- **Persistence & OTP** — PostgreSQL (async SQLAlchemy) for application + OTP records, with an SMS OTP service (mock / Twilio / SMSLocal).
- **REST API + external-agent API** — a full loan-application REST API, plus HTTP tool endpoints so any external voice/chat agent platform can drive the same browser.
- **One-container deploy** — FastAPI + Playwright + Xvfb + x11vnc + noVNC behind nginx, ready for Railway, Google Cloud Run, or any Docker host.

---

## 🏗️ Architecture

```
                 ┌──────────────────────────── one container ────────────────────────────┐
  Browser  ◄───► │  nginx (:8080)                                                          │
  frontend       │   ├── /ws            → FastAPI (:8000)  ── Gemini Live API (voice/text)  │
                 │   ├── /api/loan/*    → FastAPI          ── PostgreSQL (SQLAlchemy async) │
                 │   ├── /agent/*       → FastAPI          ── external-agent tool calls     │
                 │   ├── /api-proxy/*   → FastAPI          ── optional generic CORS proxy   │
                 │   └── /vnc/*         → noVNC (:6080) ── x11vnc ── Xvfb :99                │
                 │                                                    ▲                     │
                 │  FastAPI ── Playwright ── headed Chromium ─────────┘  (the live browser) │
                 └─────────────────────────────────────────────────────────────────────────┘
```

The Gemini model is given two function-calling tools (`fill_field`, `click_button`). As the conversation progresses it calls those tools; the backend executes them with Playwright against the target form, sends the result back to the model, and the model continues the dialogue.

---

## 🚀 Quick start

### Prerequisites
- Python 3.11+
- A Gemini API key (https://aistudio.google.com/apikey) **or** a Google Cloud project (Vertex AI)
- Playwright's Chromium (installed below)
- *(Optional)* PostgreSQL, if you want application/OTP persistence

### Install & run
```bash
# 1. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 2. Configure environment
cp .env.example .env
#    then edit .env (at minimum set GEMINI_API_KEY and FORM_URL)

# 3. Run the server
python app.py
#    or: uvicorn app:app --host 0.0.0.0 --port 8000
```

The server starts on `http://localhost:8000`.
Point `FORM_URL` at the form you want the agent to fill. For a quick local test you can serve the included sample form (`dummy_site/index.html`) and set `FORM_URL` to it.

---

## ⚙️ Configuration

All configuration is read from environment variables (see `config.py` and `.env.example`). The most important ones:

| Variable | Purpose | Example |
|---|---|---|
| `USE_VERTEX_AI` | `false` = use an API key, `true` = use Vertex AI | `false` |
| `GEMINI_API_KEY` | Gemini API key (when `USE_VERTEX_AI=false`) | `your-gemini-api-key` |
| `GOOGLE_CLOUD_PROJECT` | GCP project (when `USE_VERTEX_AI=true`) | `your-gcp-project-id` |
| `GEMINI_DEFAULT_MODEL` | Model for **talk** (audio) mode | `gemini-live-2.5-flash-native-audio` |
| `GEMINI_TEXT_CHAT_MODEL` | Model for **chat** (text) mode | `gemini-2.0-flash` |
| `GEMINI_DEFAULT_VOICE` | Voice for audio responses | `Leda` |
| `DEFAULT_OUTPUT_MODE` | Default output mode | `audio` or `text` |
| `FORM_URL` | The form the Playwright browser opens and fills | `https://your-frontend.example.com/loan-application` |
| `DB_HOST` / `DB_PORT` / `DB_USER` / `DB_PASSWORD` / `DB_NAME` | PostgreSQL connection | `localhost` / `5432` / `postgres` / … / `loan_db` |
| `SMS_PROVIDER` | `mock`, `twilio`, or `smslocal` | `mock` |
| `PROXY_UPSTREAM_URL` | *(optional)* upstream for the `/api-proxy/*` CORS proxy | *(unset)* |

> **Secrets never live in the repo.** `.env` and `run-env.yaml` are gitignored; only the `*.example` templates are committed.

The agent's entire behavior — persona, conversation flow, validation rules, value conversions, language handling — is defined in **`system_prompt.txt`**. Edit that file to change how the assistant behaves or to set your own brand/persona.

---

## 📡 API reference

### WebSocket — `/ws`
Main real-time endpoint. Choose the mode with a query param:

- `ws://localhost:8000/ws?mode=talk` — voice + text (native audio)
- `ws://localhost:8000/ws?mode=chat` — text only

**Send:**
```js
// Text
ws.send(JSON.stringify({ type: 'text', text: 'Hello' }));
// Audio (PCM, 16 kHz, 16-bit, mono) — talk mode
ws.send(pcmAudioBuffer);
```

**Receive** — JSON events such as `connected`, `text`, `inputTranscription`, `toolResult`, `generationComplete`, `turnComplete`, `interrupted`, `ping`, `error`; plus binary audio blobs in talk mode.

### Loan REST API — `/api/loan/*`
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/loan/send-otp` | Send an OTP to a phone number |
| `POST` | `/api/loan/verify-otp` | Verify the OTP |
| `POST` | `/api/loan/applications` | Create a loan application |
| `GET` | `/api/loan/applications` | List applications |
| `GET` | `/api/loan/applications/{application_id}` | Fetch one application |

### External-agent tool calls — `/agent/*`
Let a hosted agent platform drive the same browser over HTTP:
`POST /agent/session/start`, `POST /agent/fill-field`, `POST /agent/click-button`, `GET /agent/sessions`, `POST /agent/sessions/close-all`.

### Utility
`GET /api/config` (effective config), `GET /health` (health check), `GET /docs` (Swagger UI), `/vnc/vnc.html` (live browser view), `/api-proxy/*` (optional CORS proxy).

---

## 🛠️ Agent tools

Gemini is given exactly two tools and calls them as the conversation unfolds:

| Tool | Description | Parameters |
|---|---|---|
| `fill_field` | Fill one field of the form | `field_name`, `value` |
| `click_button` | Advance the form / submit a step | `button` |

`fill_field` understands these field names: `mobile`, `terms`, `otp`, `pan`, `full_name`, `consent1`, `consent2`, `email`, `dob`, `income`, `building`, `road`, `pincode`, `city`, `state`, `gender`, `employment`.

`click_button` accepts: `apply_now`, `verify_continue`, `continue`, `get_loan_offer`, `back_to_step4`.

A browser session is created automatically when a WebSocket connects and is cleaned up on disconnect; idle sessions are also reaped after 1 hour to free memory.

---

## 🧪 Testing

```bash
# Text conversation flow against a running server
python test_client.py

# Exercise both chat and talk modes
python test_modes.py

# Direct chat-flow / function-calling test
python test_chat_flow.py
```

`postman_collection.json` is also included for poking the REST and agent endpoints by hand.

---

## 🐳 Deployment

The included `Dockerfile` builds a single self-contained image (FastAPI + Playwright + Xvfb + x11vnc + noVNC behind nginx).

```bash
docker build -t ai-form-filling-backend .
docker run -p 8080:8080 \
  -e GEMINI_API_KEY=your-key \
  -e FORM_URL=https://your-form.example.com/loan-application \
  ai-form-filling-backend
```

- **Railway:** deploy from the repo — `railway.json` sets the Dockerfile builder and `/health` check. See **`DEPLOYMENT.md`** for the full variable list and step-by-step guide.
- **Google Cloud Run:** the image reads `PORT` and exposes `8080`, so it deploys as-is.
- Give the service **≥ 2 GB RAM** — Chromium is memory-hungry.

---

## 📁 Project structure

```
ai-form-filling-agent-backend/
├── app.py                 # FastAPI app, WebSocket handler, Gemini tool wiring
├── config.py              # Environment-driven configuration
├── playwright_service.py  # Browser automation + form field/button selector maps
├── system_prompt.txt      # The agent's behavior, validation & conversion rules
├── loan_routes.py         # /api/loan/* REST endpoints
├── agent_routes.py        # /agent/* external-agent tool endpoints
├── proxy_routes.py        # /api-proxy/* generic CORS proxy (optional)
├── database.py            # Async SQLAlchemy engine + init
├── models.py              # LoanApplication & OTPVerification models
├── sms_service.py         # OTP + SMS (mock / Twilio / SMSLocal)
├── dummy_site/            # Self-contained sample 5-step form for local testing
├── Dockerfile             # Single-container build (nginx + Chromium + noVNC)
├── nginx.conf             # Reverse proxy for all routes + noVNC
├── start-cloudrun.sh      # Container entrypoint (starts Xvfb, VNC, FastAPI, nginx)
├── railway.json           # Railway build/deploy config
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template (no secrets)
├── run-env.example.yaml   # Deploy-time variable checklist (no secrets)
├── test_client.py / test_modes.py / test_chat_flow.py
└── postman_collection.json
```

---

## 🧰 Tech stack

Python · FastAPI · Google Gemini Live API (`google-genai`) · Playwright · PostgreSQL + SQLAlchemy (async) · WebSockets · nginx · Xvfb / x11vnc / noVNC · Docker.

---

## 📝 License

Released under the **MIT License** — see [`LICENSE`](./LICENSE).
