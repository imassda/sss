# server.py
from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import json
import threading

app = Flask(__name__)
CORS(app)

DATA_FILE = "data.json"
lock = threading.Lock()

# initial data structure
default_data = {"field1": "", "field2": ""}

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_data.copy()
    return default_data.copy()

def save_data(data):
    # atomic-ish write
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, DATA_FILE)

# load on start
data = load_data()

@app.get("/data")
def get_data():
    # Return both fields
    with lock:
        return jsonify(data)

@app.post("/data/<int:field_id>")
def post_data(field_id):
    """
    POST /data/1  with JSON: { "text": "..." }
    POST /data/2  with JSON: { "text": "..." }
    """
    if field_id not in (1, 2):
        return jsonify({"error": "field_id must be 1 or 2"}), 400

    json_body = request.get_json(force=True, silent=True)
    if not json_body or "text" not in json_body:
        return jsonify({"error": "JSON body with 'text' required"}), 400

    text = str(json_body["text"])

    key = f"field{field_id}"
    with lock:
        data[key] = text
        try:
            save_data(data)
        except Exception as e:
            # save failure shouldn't break API
            print("Failed to save data:", e)

        return jsonify(data)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    # Do not use debug=True in production
    app.run(host="0.0.0.0", port=port)
