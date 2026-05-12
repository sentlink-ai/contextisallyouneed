"""
app.py — Flask web server for ContextIsAllYouNeed.
Run: python app.py
Open in browser: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
from chat import chat_with_params

app = Flask(__name__, static_folder="static")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json()
    prompt = data.get("prompt", "").strip()
    use_internet = data.get("use_internet", False)
    thinking_level = data.get("thinking_level", "low")

    if not prompt:
        return jsonify({"error": "Prompt cannot be empty"}), 400

    response, elapsed, sources, web_context = chat_with_params(
        prompt, thinking_level=thinking_level, use_internet=use_internet
    )

    return jsonify({
        "response": response,
        "elapsed": round(elapsed, 2),
        "sources": sources,
        "web_context": web_context,
    })


if __name__ == "__main__":
    print("🚀 ContextIsAllYouNeed server started at http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)