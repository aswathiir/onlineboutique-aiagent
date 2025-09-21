import os
import base64
import io
import time
from typing import Dict, Any, List

from flask import Flask, request, jsonify
import requests
from pydub import AudioSegment

# Gemini client
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)

MODEL_TEXT = os.getenv("GEMINI_MODEL_TEXT", "gemini-1.5-flash")
MODEL_VISION = os.getenv("GEMINI_MODEL_VISION", "gemini-1.5-pro-vision")


def respond(status: int, payload: Dict[str, Any]):
    return jsonify(payload), status


def call_gemini_text(prompt: str, system_instruction: str = None) -> Dict[str, Any]:
    try:
        model = genai.GenerativeModel(MODEL_TEXT)
        final_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
        resp = model.generate_content(final_prompt)
        return {"text": resp.text}
    except Exception as e:
        return {"error": str(e)}


def call_gemini_vision(image_bytes: bytes, text: str = "") -> Dict[str, Any]:
    try:
        model = genai.GenerativeModel(MODEL_VISION)
        img_part = {"mime_type": "image/png", "data": image_bytes}
        parts = [img_part]
        if text:
            parts.append(text)
        resp = model.generate_content(parts)
        return {"text": resp.text}
    except Exception as e:
        return {"error": str(e)}


def simple_sentiment(text: str) -> Dict[str, Any]:
    prompt = f"Classify the sentiment of the following text as Positive, Neutral, or Negative. Also rate confidence 0-1 and explain briefly.\n\nText: {text}"
    out = call_gemini_text(prompt)
    return out


def negative_signal_detected(analysis_text: str) -> bool:
    lowered = (analysis_text or "").lower()
    return any(k in lowered for k in ["negative", "frustrat", "confus", "hesitat"]) \
        or ("confidence" in lowered and any(x in lowered for x in ["0.0", "0.1", "0.2", "0.3"]))


@app.route("/health", methods=["GET"])
def health():
    return respond(200, {"status": "ok"})


@app.route("/concierge/query", methods=["POST"])
def concierge_query():
    """
    Accepts JSON:
    {
      "type": "text" | "image" | "audio",
      "text": "...",               # when type=text
      "image": "<base64>",         # when type=image (png/jpg)
      "audio": "<base64>"          # when type=audio (wav/mp3)
    }
    """
    data = request.get_json(silent=True) or {}
    query_type = data.get("type", "text")
    start = time.time()

    if query_type == "text":
        prompt = data.get("text", "")
        result = call_gemini_text(
            f"You are a helpful shopping concierge for an e-commerce boutique. Answer concisely and, when appropriate, suggest relevant product categories from the catalog (e.g., 'vintage', 'office', 'photography').\n\nUser: {prompt}"
        )
        return respond(200, {"type": "text", "result": result, "latency_s": round(time.time()-start, 3)})

    if query_type == "image":
        b64 = data.get("image")
        if not b64:
            return respond(400, {"error": "image (base64) required"})
        try:
            img_bytes = base64.b64decode(b64)
        except Exception as e:
            return respond(400, {"error": f"invalid base64 image: {e}"})

        hint = data.get("text", "Identify objects in this image and suggest similar products/categories from our boutique.")
        result = call_gemini_vision(img_bytes, hint)
        return respond(200, {"type": "image", "result": result, "latency_s": round(time.time()-start, 3)})

    if query_type == "audio":
        # Basic placeholder pipeline: convert to wav and send a summarization prompt.
        # For production: integrate Whisper or Google STT.
        b64 = data.get("audio")
        if not b64:
            return respond(400, {"error": "audio (base64) required"})
        try:
            raw = base64.b64decode(b64)
            # Try decode with pydub (requires ffmpeg in the container runtime)
            audio = AudioSegment.from_file(io.BytesIO(raw))
            buf = io.BytesIO()
            audio.export(buf, format="wav")
            wav_bytes = buf.getvalue()
        except Exception as e:
            # Fallback: treat as unknown audio and ask Gemini to infer intent from 'audio provided'
            wav_bytes = None

        prompt = "Transcribe the provided user audio and respond helpfully as a shopping concierge. If audio isn't decodable, infer likely user intent and proceed."
        # Gemini 1.5 can handle audio in some modalities; here we send text-only fallback for reliability.
        result = call_gemini_text(prompt)
        return respond(200, {"type": "audio", "result": result, "latency_s": round(time.time()-start, 3)})

    return respond(400, {"error": "unknown type"})


@app.route("/events/session", methods=["POST"])
def events_session():
    """
    Receives clickstream/typed words/pause times.
    Example body:
    {
      "events": [{"type": "click", "target": "#buy", "ts": 12345}, ...],
      "notes": "user typed: 'not sure'"
    }
    """
    data = request.get_json(silent=True) or {}
    notes = data.get("notes", "")
    sentiment = simple_sentiment(notes)

    auto_help = None
    if isinstance(sentiment, dict) and negative_signal_detected(sentiment.get("text")):
        # trigger concierge help automatically
        auto_help = call_gemini_text("User may be stuck. Offer guidance to help choose a product.")

    return respond(200, {
        "sentiment": sentiment,
        "auto_intervention": auto_help
    })


@app.route("/trust/reviews", methods=["POST"])  # POST to allow product_id in body
def trust_reviews():
    """
    Returns summarized reviews/FAQs for a product. Accepts {"product_id": "..."}
    Uses mock reviews if no backing service.
    """
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id", "OLJCESPC7Z")

    mock_reviews: List[str] = [
        "Great quality, matches the vintage description.",
        "Arrived quickly. Packaging was ok.",
        "Not as sturdy as expected but looks great on the desk.",
        "Good gift idea for photography lovers.",
    ]
    prompt = (
        "You are an e-commerce trust assistant. Summarize the following customer reviews into pros/cons, common FAQs, and a one-line social proof.\n"
        f"Product: {product_id}\nReviews: {mock_reviews}"
    )
    summary = call_gemini_text(prompt)

    # Optional social proof signal (mock)
    social = {
        "recent_purchases": 10,
        "window": "last hour",
        "message": "10 bought this in the last hour"
    }

    return respond(200, {"summary": summary, "social_proof": social})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
