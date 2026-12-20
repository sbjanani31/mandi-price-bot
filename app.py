import hashlib
import os
from pathlib import Path

from elevenlabs.client import ElevenLabs
from flask import Flask, jsonify, request, send_file, render_template

from translations import ITEMS, LANG_NAMES, STRINGS

app = Flask(__name__)

# ---- ElevenLabs (key comes from an environment variable, never the browser) ----
ELEVEN_KEY = os.environ.get("ELEVEN_API_KEY", "").strip()
VOICE_ID = os.environ.get("ELEVEN_VOICE_ID", "").strip()  # your voice_id from the notebook
eleven = ElevenLabs(api_key=ELEVEN_KEY) if ELEVEN_KEY else None

AUDIO_DIR = Path("audio_cache")
AUDIO_DIR.mkdir(exist_ok=True)


# ---- PRICE DATA (from prices.csv exported from the notebook) ----
import pandas as pd
from functools import lru_cache

df = pd.read_csv("prices.csv", parse_dates=["date"])
df["commodity_l"] = df["commodity"].str.lower()


def price_insight(data, commodity):
    d = data[data["commodity_l"] == commodity.lower()]
    if d.empty:
        return None
    daily = d.groupby("date")["price_per_kg"].mean().sort_index()
    today = daily.iloc[-1]
    avg7 = daily.tail(7).mean()
    change = (today - avg7) / avg7 * 100
    return today, change


@lru_cache(maxsize=2048)
def get_price(item, area):
    """Return (price per kg, % change vs last 7 days) or None."""
    data = df[df["market"] == area] if area else df
    r = price_insight(data, item)
    if not r:
        return None
    return float(r[0]), float(r[1])


def areas():
    return sorted(df["market"].dropna().unique().tolist())
# -----------------------------------------------------------------------------


def build_text(item, area, lang):
    s = STRINGS.get(lang, STRINGS["en"])
    name = ITEMS[item].get(lang, ITEMS[item]["en"])
    data = get_price(item, area)
    if not data:
        return s["nodata"], s["nodata"]
    p, change = data
    status = s["high"] if change > 10 else s["low"] if change < -10 else s["normal"]
    arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
    text = s["price"].format(item=name, p=p, arrow=arrow, c=change) + "\n" + status
    return text, f"{name}. {status}"  # second value is what the voice says


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/config")
def config():
    lang = request.args.get("lang", "en")
    s = STRINGS.get(lang, STRINGS["en"])
    return jsonify(
        languages=LANG_NAMES,
        areas=areas(),
        strings={"welcome": s["welcome"], "pick_area": s.get("pick_area", "")},
        items=[
            {"key": k, "name": v.get(lang, v["en"]), "emoji": v["emoji"]}
            for k, v in ITEMS.items()
        ],
    )


@app.get("/api/price")
def price():
    item = request.args.get("item", "")
    area = request.args.get("area", "")
    lang = request.args.get("lang", "en")
    if item not in ITEMS:
        return jsonify(error="unknown item"), 400
    text, spoken = build_text(item, area, lang)
    data = get_price(item, area)
    return jsonify(
        text=text,
        speak=spoken,
        price=round(data[0]) if data else None,
        change=data[1] if data else None,
    )


@app.get("/api/speak")
def speak():
    text = request.args.get("text", "").strip()[:500]
    if not text:
        return jsonify(error="no text"), 400
    if not eleven or not VOICE_ID:
        return jsonify(error="ElevenLabs is not configured on the server"), 500

    path = AUDIO_DIR / (hashlib.sha256(text.encode()).hexdigest() + ".mp3")
    if not path.exists():  # cache: each phrase is generated only once
        audio = eleven.text_to_speech.convert(
            text=text,
            voice_id=VOICE_ID,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        with open(path, "wb") as f:
            for chunk in audio:
                f.write(chunk)
    return send_file(path, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
