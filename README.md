# ⚙️ JOHN — Backend API

> Production-ready REST API for the JOHN chatbot — streaming AI responses powered by **Solar Pro 3** via OpenRouter, deployed on Render.

---

## ✨ Features

- 🌊 **Server-Sent Events (SSE)** — real-time token streaming to any client
- 🧠 **Multi-session support** — isolated conversation history per session ID
- 🔒 **CORS enabled** — accepts requests from any frontend origin
- 🚀 **Render-ready** — includes `Procfile` for zero-config deployment

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Python · Flask · Gunicorn |
| LLM | Solar Pro 3 (`upstage/solar-pro-3:free`) |
| Provider | OpenRouter |
| Hosting | Render |

---

## 📡 API Reference

### `POST /chat`

Send a message and receive a streaming SSE response.

**Request body:**
```json
{
  "message": "Hello!",
  "session_id": "optional-existing-session-id"
}
```

**SSE Events:**

| Event type | Payload |
|------------|---------|
| `start` | `{ "type": "start", "session_id": "..." }` |
| `token` | `{ "type": "token", "token": "..." }` |
| `done` | `{ "type": "done" }` |

---

### `DELETE /chat/<session_id>`

Clear a session's conversation history.

```bash
curl -X DELETE https://your-app.onrender.com/chat/<session_id>
```

---

## 🚀 Deploy to Render

1. Push this folder to a GitHub repo
2. Go to [render.com](https://render.com) → **New → Web Service**
3. Connect your repo and set:

| Field | Value |
|-------|-------|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn main:app` |

4. Add environment variable:

| Key | Value |
|-----|-------|
| `OPENROUTER_API_KEY` | Your OpenRouter API key |

---

## 🏃 Run Locally

```bash
pip install -r requirements.txt
set OPENROUTER_API_KEY=your_key_here
python main.py
```

---

## 📁 Structure

```
backend/
├── main.py              # Flask app + streaming API
├── requirements.txt     # Python dependencies
└── Procfile             # Render start command
```

---

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENROUTER_API_KEY` | Your OpenRouter API key |
| `PORT` | Auto-set by Render |
