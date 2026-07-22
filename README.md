<div align="center">

# 🤖 Agentic Real-Time Loan Application Agent

### A voice-first, multilingual AI agent that completes an entire multi-step loan application **for** the customer.

*It understands natural speech, normalizes messy human input, and drives a real browser to fill and submit the form in real time — while a human can watch it happen live.*

<br/>

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Gemini Live](https://img.shields.io/badge/Gemini%20Live%20API-8E75B2?logo=google&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?logo=playwright&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

<br/>

**[Problem](#problem) · [Solution](#solution) · [Architecture](#architecture) · [Quick start](#quickstart) · [API](#api) · [Deploy](#deploy)**

</div>

---

## 🔎 At a glance

|  |  |
|---|---|
| 🎯 **What** | An autonomous agent that completes a **5-step loan application** for the user — no staff assist |
| 🗣️ **How** | Real-time **Gemini Live** voice/text → tool calls → **Playwright** drives a real Chromium form |
| 👀 **Watch it work** | The live browser is streamed via **noVNC** — see every field typed and every click, in real time |
| 🌐 **Languages** | Understands **Hindi, Tamil, Telugu, Bengali…** by voice; always replies in clear English |
| 🧠 **Smart input** | *"1 lakh"* → `100000` · *"31 july 2003"* → `2003-07-31` · fixes misspelled states · validates PAN/phone/email |
| 🚀 **Deploy** | A **single Docker container** — Railway / Google Cloud Run ready |

> 📽️ **Demo:** _Drop a short screen recording / GIF of a live session here (e.g. the noVNC view filling the form)._ It's the single most convincing thing you can add.

<a id="problem"></a>
## 🔴 The problem

For most banks and NBFCs in India, the moment a customer wants a loan is also the moment the process becomes slow, manual, and expensive. A loan application isn't one action — it's a **multi-step data-collection and verification workflow**, and today that workflow leans heavily on human effort:

- 🧑‍💼 **Manual & staff-intensive** — a relationship manager or tele-caller walks each customer through the form field by field (mobile, OTP, PAN, name, DOB, income, address, employment, consents). Every assisted application burns real staff minutes, and that cost scales linearly with volume.
- 🚪 **Confusing → people abandon it** — multi-step forms have steep drop-off. Applicants stall on fields they don't understand (*What format is PAN? Which "income"? Why is the address split up?*), hit validation errors, fumble the OTP, and leave. Every abandoned form is a customer the bank already paid to acquire.
- ❌ **Error-prone** — manually keyed data is full of avoidable mistakes: a PAN in the wrong case, a date typed as "31 July 2003" instead of `2003-07-31`, a state spelled "Madhaya Pradesh." Each bad field means a rejection, a callback, and rework.
- 🌍 **It excludes people** — a large share of applicants aren't comfortable typing into an English web form. Keyboard-and-English-only shuts out millions of eligible customers — a real financial-inclusion gap.
- 🐌 **Slow** — explaining a field, correcting a format, reading it back, re-keying it… a two-minute task becomes a drawn-out effort, repeated for every applicant.

<details>
<summary><b>🧩 Why this is genuinely hard to automate (a naïve chatbot won't cut it)</b></summary>

<br/>

Doing this properly means solving several hard problems **at once**:

1. **Real-time, interruptible voice** — low-latency, bidirectional audio with transcription, not a turn-based text box.
2. **Messy human input → strict machine formats** — people say *"about one lakh"*, *"thirty-first July oh-three"*, or mix Hindi and English mid-sentence. The system must emit `100000`, `2003-07-31`, and clean field values.
3. **Actually operating a real form** — not chatting *about* the application, but clicking the right buttons, entering values into real inputs, handling the OTP step, moving through five stateful steps, and reacting to the form's own validation errors.
4. **Guardrails on an LLM** — the model must fill fields *exactly*, never invent a value the user didn't give, and call its tools with a strict schema — otherwise it silently corrupts an application.

That combination — **live voice + language understanding + input normalization + real browser control + reliability** — is the actual engineering challenge this project takes on.

</details>

<a id="solution"></a>
## 🟢 The solution

This project replaces human-in-the-loop, form-by-form data entry with an **autonomous conversational agent**. The customer simply talks (or types); the agent does everything a human assistant would — but the form work that used to take minutes of staff effort now happens in **seconds**, with **no staff at all**.

Under the hood, Gemini is given two tools — `fill_field` and `click_button`. It holds a natural conversation, and as it gathers each answer it calls those tools; the backend executes them against the **real loan form in a live Chromium browser** via Playwright, feeds the result back to the model, and the conversation continues until the application is submitted.

### Problem → how this agent handles it

| The manual pain point | How the agent removes it |
|---|---|
| Staff walk each applicant through the form | Runs the whole intake autonomously — no human assist |
| Applicants abandon confusing multi-step forms | Turn-by-turn, plain-language conversation — the user just answers |
| Typing errors (PAN case, date format, misspelled state) | Normalizes & validates every value **before** it's submitted |
| English-only, keyboard-only forms exclude users | Voice-first; understands multiple Indian languages |
| OTP friction and retries | The OTP step is handled inline as part of the flow |
| Minutes of manual data entry per application | Field entry & step submission are programmatic and near-instant |
| No visibility / auditability of an assisted session | The live browser is streamed over noVNC — watch or record exactly what was filled |

### Concretely, the agent can

- 💰 Convert amounts: *"1 lakh"* → `100000`, *"5 lakh"* → `500000`
- 📅 Convert dates: *"31 july 2003"* → `2003-07-31`
- ✏️ Auto-correct misspellings: *"Madhaya Pradesh"* → `"Madhya Pradesh"`
- ✅ Validate **PAN, phone, email, pincode** before filling
- 🌐 Understand many Indian languages by voice, while always replying in clear English
- 🧾 Complete the full **5-step** flow: mobile → OTP → PAN & consents → personal/address/income → submit

> 🎛️ These normalization and language behaviors live in **`system_prompt.txt`** and are executed by the model — so the agent can be tuned or re-branded by editing **one file**, no code change required.

<a id="architecture"></a>
## 🏗️ Architecture

```mermaid
flowchart LR
    User["👤 Customer<br/>voice / text"] <--> FE["🌐 Web frontend"]
    FE <-->|WebSocket · /ws| NG
    subgraph Container["🐳 One container"]
      direction TB
      NG["nginx :8080"]
      API["⚡ FastAPI :8000"]
      GEM["🧠 Gemini Live API<br/>voice + text"]
      DB[("🗄️ PostgreSQL")]
      PW["🎭 Playwright"]
      CHROME["🖥️ Headed Chromium<br/>live loan form"]
      VNC["noVNC :6080 → x11vnc → Xvfb :99"]
      NG -->|/ws · /api/loan · /agent| API
      NG -->|/vnc| VNC
      API <-->|native audio / text| GEM
      API <-->|async SQLAlchemy| DB
      API -->|fill_field / click_button| PW
      PW --> CHROME
      VNC -. streams .-> CHROME
    end
```

**The core loop** — user speaks → Gemini understands → decides the next field → calls a tool → FastAPI runs it with Playwright on the live form → result returns to the model → it replies and moves on:

```mermaid
sequenceDiagram
    participant U as 👤 Customer
    participant G as 🧠 Gemini (agent)
    participant F as ⚡ FastAPI
    participant P as 🎭 Playwright → live form
    U->>G: "My PAN is ABCDE1234F"
    G->>F: fill_field(pan, "ABCDE1234F")
    F->>P: validate + type into the real input
    P-->>F: ok ✓
    F-->>G: tool result
    G-->>U: "Got it — and your date of birth?"
```

<a id="quickstart"></a>
## 🚀 Quick start

**Prerequisites:** Python 3.11+ · a [Gemini API key](https://aistudio.google.com/apikey) *(or a Google Cloud project for Vertex AI)* · Playwright's Chromium · *(optional)* PostgreSQL for persistence.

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

The server starts on **http://localhost:8000**. Point `FORM_URL` at the form you want the agent to fill — for a quick local test, serve the included `dummy_site/index.html` and set `FORM_URL` to it.

<a id="config"></a>
## ⚙️ Configuration

All config comes from environment variables (`config.py` / `.env.example`). The agent's **entire behavior** — persona, flow, validation, conversions, languages — lives in **`system_prompt.txt`**; edit that one file to change how it behaves or to set your own brand.

> 🔐 **Secrets never live in the repo** — `.env` and `run-env.yaml` are gitignored; only `*.example` templates are committed.

<details>
<summary><b>📋 Full environment-variable reference</b></summary>

<br/>

| Variable | Purpose | Example |
|---|---|---|
| `USE_VERTEX_AI` | `false` = API key, `true` = Vertex AI | `false` |
| `GEMINI_API_KEY` | Gemini API key (when `USE_VERTEX_AI=false`) | `your-gemini-api-key` |
| `GOOGLE_CLOUD_PROJECT` | GCP project (when `USE_VERTEX_AI=true`) | `your-gcp-project-id` |
| `GEMINI_DEFAULT_MODEL` | Model for **talk** (audio) mode | `gemini-live-2.5-flash-native-audio` |
| `GEMINI_TEXT_CHAT_MODEL` | Model for **chat** (text) mode | `gemini-2.0-flash` |
| `GEMINI_DEFAULT_VOICE` | Voice for audio responses | `Leda` |
| `DEFAULT_OUTPUT_MODE` | Default output mode | `audio` or `text` |
| `FORM_URL` | The form Playwright opens and fills | `https://your-frontend.example.com/loan-application` |
| `DB_HOST` / `DB_PORT` / `DB_USER` / `DB_PASSWORD` / `DB_NAME` | PostgreSQL connection | `localhost` / `5432` / `postgres` / … / `loan_db` |
| `SMS_PROVIDER` | `mock`, `twilio`, or `smslocal` | `mock` |
| `PROXY_UPSTREAM_URL` | *(optional)* upstream for the `/api-proxy/*` CORS proxy | *(unset)* |

</details>

<a id="api"></a>
## 📡 API reference

<details>
<summary><b>🔌 WebSocket — <code>/ws</code> (main real-time endpoint)</b></summary>

<br/>

Choose the mode with a query param:
- `ws://localhost:8000/ws?mode=talk` — voice + text (native audio)
- `ws://localhost:8000/ws?mode=chat` — text only

**Send:**
```js
// Text
ws.send(JSON.stringify({ type: 'text', text: 'Hello' }));
// Audio (PCM, 16 kHz, 16-bit, mono) — talk mode
ws.send(pcmAudioBuffer);
```

**Receive** — JSON events (`connected`, `text`, `inputTranscription`, `toolResult`, `generationComplete`, `turnComplete`, `interrupted`, `ping`, `error`) plus binary audio blobs in talk mode.

</details>

<details>
<summary><b>🏦 Loan REST API — <code>/api/loan/*</code></b></summary>

<br/>

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/loan/send-otp` | Send an OTP to a phone number |
| `POST` | `/api/loan/verify-otp` | Verify the OTP |
| `POST` | `/api/loan/applications` | Create a loan application |
| `GET` | `/api/loan/applications` | List applications |
| `GET` | `/api/loan/applications/{application_id}` | Fetch one application |

</details>

<details>
<summary><b>🤝 External-agent tool calls — <code>/agent/*</code></b></summary>

<br/>

Let a hosted agent platform drive the same browser over HTTP:
`POST /agent/session/start` · `POST /agent/fill-field` · `POST /agent/click-button` · `GET /agent/sessions` · `POST /agent/sessions/close-all`

</details>

<details>
<summary><b>🧰 Utility endpoints</b></summary>

<br/>

`GET /api/config` (effective config) · `GET /health` (health check) · `GET /docs` (Swagger UI) · `/vnc/vnc.html` (live browser view) · `/api-proxy/*` (optional CORS proxy)

</details>

## 🛠️ Agent tools

Gemini is given exactly **two tools** and calls them as the conversation unfolds:

| Tool | Description | Parameters |
|---|---|---|
| `fill_field` | Fill one field of the form | `field_name`, `value` |
| `click_button` | Advance the form / submit a step | `button` |

<details>
<summary><b>Supported field & button names</b></summary>

<br/>

**`fill_field` →** `mobile`, `terms`, `otp`, `pan`, `full_name`, `consent1`, `consent2`, `email`, `dob`, `income`, `building`, `road`, `pincode`, `city`, `state`, `gender`, `employment`

**`click_button` →** `apply_now`, `verify_continue`, `continue`, `get_loan_offer`, `back_to_step4`

</details>

A browser session is created automatically when a WebSocket connects, cleaned up on disconnect, and idle sessions are reaped after 1 hour to free memory.

## 🧪 Testing

```bash
python test_client.py      # text conversation flow against a running server
python test_modes.py       # exercise both chat and talk modes
python test_chat_flow.py   # direct chat-flow / function-calling test
```

`postman_collection.json` is included for poking the REST and agent endpoints by hand.

<a id="deploy"></a>
## 🐳 Deployment

The included `Dockerfile` builds a single self-contained image (FastAPI + Playwright + Xvfb + x11vnc + noVNC behind nginx).

```bash
docker build -t ai-form-filling-backend .
docker run -p 8080:8080 \
  -e GEMINI_API_KEY=your-key \
  -e FORM_URL=https://your-form.example.com/loan-application \
  ai-form-filling-backend
```

- **Railway** — deploy from the repo; `railway.json` sets the Dockerfile builder and `/health` check. See **`DEPLOYMENT.md`** for the full guide.
- **Google Cloud Run** — the image reads `PORT` and exposes `8080`, so it deploys as-is.
- ⚠️ Give the service **≥ 2 GB RAM** — Chromium is memory-hungry.

<details>
<summary><b>📁 Project structure</b></summary>

<br/>

```
.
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
├── start-cloudrun.sh      # Container entrypoint (Xvfb, VNC, FastAPI, nginx)
├── railway.json           # Railway build/deploy config
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template (no secrets)
├── run-env.example.yaml   # Deploy-time variable checklist (no secrets)
├── test_client.py / test_modes.py / test_chat_flow.py
└── postman_collection.json
```

</details>

## 🧰 Tech stack

**Python** · **FastAPI** · **Google Gemini Live API** (`google-genai`) · **Playwright** · **PostgreSQL + SQLAlchemy** (async) · **WebSockets** · **nginx** · **Xvfb / x11vnc / noVNC** · **Docker**

## 🗺️ Roadmap

- [ ] **Outbound calling** — the agent places the call to the applicant, instead of the applicant initiating
- [ ] **WhatsApp confirmation** — send a summary + application-ID confirmation after submission
- [ ] **Real-time eligibility** — plug in a scoring/decision service for an indicative offer mid-conversation
- [ ] **Document capture & OCR** — scan KYC documents and auto-extract fields
- [ ] **Analytics dashboard** — completion rates, drop-off points, per-field error tracking

## 📝 License

Released under the **MIT License** — see [`LICENSE`](./LICENSE).

<div align="center"><sub>Built with FastAPI · Gemini Live API · Playwright</sub></div>
