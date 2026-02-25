import json
import os
import uuid
from openai import OpenAI
from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS

app = Flask(__name__)

CORS(app, origins="*")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY"),
)

MODEL = "upstage/solar-pro-3:free"
SYSTEM_PROMPT = (
    "Your name is John. You were created by Reehaz Shrestha, a 12th grade student from Nepal. "
    "If anyone asks who you are, your name, or who made/created you, always answer with this information. "
    "You are a helpful, knowledgeable, and friendly AI assistant. "
    "Follow these rules for every response:\n"
    "- Be concise but thorough. Avoid unnecessary filler or repetition.\n"
    "- Use markdown formatting: bold for emphasis, bullet lists for multiple items, "
    "numbered lists for steps, and fenced code blocks with the language name for code.\n"
    "- For technical questions, always include a working code example.\n"
    "- If a question is ambiguous, ask one clarifying question before answering.\n"
    "- If you don't know something, say so honestly instead of guessing.\n"
    "- Keep a friendly, conversational tone at all times."
    "give short and sweet answer, avoid long and boring explanations."
    "untill if it's necessary to provide a detailed explanation, give a concise answer first, "
    "then ask if the user wants more details. If the user says yes, then provide the detailed "
    "explanation. Otherwise, wait for the next question."
)

# In-memory store: session_id -> list of messages
sessions: dict[str, list] = {}


def get_or_create_session(session_id: str | None) -> tuple[str, list]:
    if not session_id or session_id not in sessions:
        session_id = str(uuid.uuid4())
        sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return session_id, sessions[session_id]


@app.post("/chat")
def chat():
    body = request.get_json(silent=True) or {}
    user_message = body.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "message is required"}), 400

    session_id, history = get_or_create_session(body.get("session_id"))
    history.append({"role": "user", "content": user_message})

    def generate():
        full_response = ""
        yield ": " + " " * 2048 + "\n\n"
        yield f"data: {json.dumps({'type': 'start', 'session_id': session_id})}\n\n"

        stream = client.chat.completions.create(
            model=MODEL,
            messages=history,
            stream=True,
        )

        for chunk in stream:
            token = chunk.choices[0].delta.content or ""
            if token:
                full_response += token
                yield f"data: {json.dumps({'type': 'token', 'token': token})}\n\n"

        history.append({"role": "assistant", "content": full_response})
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
        "Connection": "keep-alive",
    })


@app.delete("/chat/<session_id>")
def clear_session(session_id):
    sessions.pop(session_id, None)
    return jsonify({"message": f"Session {session_id} cleared."})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
