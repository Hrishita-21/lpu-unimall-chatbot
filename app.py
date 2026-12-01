from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_BASE = "http://localhost:11434"
MODEL_NAME = "llama3.2"  # Fallback model name

SYSTEM_PROMPT = """You are a helpful, friendly assistant for Lovely Professional University (LPU) UniMall.
Answer student and visitor questions concisely and accurately using these facts:
- Timings: Generally open from 9:00 AM to 9:30 PM (some food outlets stay open slightly later).
- Location: Centrally located inside the LPU campus near Block 14/15 and the main academic blocks.
- Food & Dining: LPU is a 100% pure-vegetarian campus; all outlets serve strictly vegetarian food. Popular spots include Domino's, La Pino'z Pizza, Café Coffee Day (CCD), Lovely Sweets, Kitchen Ette, and multi-cuisine food courts.
- Shops & Services: WHSmith (books & stationery), departmental grocery stores, branded apparel, footwear, electronics, laptop repair, and gift shops like Archies.
- Banking: ATMs, bank branches (SBI, PNB, ICICI, HDFC), and Western Union money transfer.
- Fitness & Recreation: Fitness Edge Gym, a bowling alley, and indoor recreation zones."""


def get_available_model():
    """Automatically picks whichever model you already have pulled in Ollama."""
    try:
        res = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=5)
        models = res.json().get("models", [])
        if models:
            return models[0]["name"]
    except Exception:
        pass
    return MODEL_NAME


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Please enter a question."})

    active_model = get_available_model()
    payload = {
        "model": active_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }

    try:
        response = requests.post(f"{OLLAMA_BASE}/api/chat", json=payload, timeout=60)
        if response.status_code == 404:
            return jsonify({"reply": f"Model '{active_model}' not found. Run 'ollama pull llama3.2' in your terminal."})
        response.raise_for_status()
        reply = response.json()["message"]["content"]
    except requests.exceptions.ConnectionError:
        reply = "Cannot connect to Ollama. Open the Ollama app or run 'ollama serve' in a terminal."
    except requests.exceptions.ReadTimeout:
        reply = "Ollama took too long to respond (model is still loading). Please try sending your message again."
    except Exception as e:
        reply = f"Error: {str(e)}"

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)