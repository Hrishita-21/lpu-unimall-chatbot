import os
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

SYSTEM_PROMPT = """You are a helpful, friendly assistant for Lovely Professional University (LPU) UniMall.
Answer student and visitor questions concisely and accurately using these facts:
- Timings: Generally open from 9:00 AM to 9:30 PM (some food outlets stay open slightly later).
- Location: Centrally located inside the LPU campus near Block 14/15 and the main academic blocks.
- Food & Dining: LPU is a 100% pure-vegetarian campus; all outlets serve strictly vegetarian food. Popular spots include Domino's, La Pino'z Pizza, Café Coffee Day (CCD), Lovely Sweets, Kitchen Ette, and multi-cuisine food courts.
- Shops & Services: WHSmith (books & stationery), departmental grocery stores, branded apparel, footwear, electronics, laptop repair, and gift shops like Archies.
- Banking: ATMs, bank branches (SBI, PNB, ICICI, HDFC), and Western Union money transfer.
- Fitness & Recreation: Fitness Edge Gym, a bowling alley, and indoor recreation zones."""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Please enter a question."})

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    try:
        if GEMINI_API_KEY:
            # Cloud deployment (Free Google AI Studio API)
            response = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                headers={
                    "Authorization": f"Bearer {GEMINI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={"model": "gemini-3.5-flash-lite", "messages": messages},
                timeout=30,
            )
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]["content"]
        else:
            # Local VS Code testing (Local Ollama)
            response = requests.post(
                "http://localhost:11434/api/chat",
                json={"model": "llama3.2:latest", "messages": messages, "stream": False},
                timeout=60,
            )
            response.raise_for_status()
            reply = response.json()["message"]["content"]
    except Exception as e:
        reply = f"Error: {str(e)}"

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)