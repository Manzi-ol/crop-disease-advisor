"""Flask web app for the crop disease advisor.

Project #56 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from advisor import CROPS, SYMPTOMS, diagnose, vision_review

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", crops=CROPS, symptoms=SYMPTOMS)


@app.get("/api/options")
def options():
    return jsonify(
        {
            "crops": CROPS,
            "symptoms": [{"key": key, "label": label} for key, label in SYMPTOMS.items()],
        }
    )


@app.post("/api/diagnose")
def api_diagnose():
    data = request.get_json(silent=True) or {}
    symptoms = data.get("symptoms") or []
    if isinstance(symptoms, str):
        symptoms = [part for part in symptoms.split(",")]
    try:
        result = diagnose(data.get("crop"), symptoms, data.get("limit", 3))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(result)


@app.post("/api/vision")
def api_vision():
    data = request.get_json(silent=True) or {}
    image = data.get("image_base64")
    if not image:
        return jsonify({"error": "image_base64 is required."}), 400
    if not os.environ.get("OPENAI_API_KEY"):
        return jsonify({"error": "Vision review needs OPENAI_API_KEY."}), 503
    text = vision_review(data.get("crop", "unknown"), image)
    if not text:
        return jsonify({"error": "Vision review failed. Try again later."}), 502
    return jsonify({"review": text})


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))