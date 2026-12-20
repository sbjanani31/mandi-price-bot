# Mandi Bot website
# 🥬 Mandi Bot — Vegetable Prices in Your Own Language

A voice-first vegetable price assistant for people who do not read or speak English.
It tells users today's market price of a vegetable, whether the price is high, low or normal,
and **speaks the answer aloud in their language**.

It runs in two places that share the same data and translations:

| Part | What it is | Where it runs |
|------|------------|---------------|
| **Telegram bot** | Chat bot with tap-only buttons | Google Colab notebook |
| **Website** | Mobile-friendly page with the same features | Flask app (local or Render) |

**Languages:** English, தமிழ் (Tamil), हिन्दी (Hindi), తెలుగు (Telugu), ಕನ್ನಡ (Kannada),
മലയാളം (Malayalam), मराठी (Marathi), বাংলা (Bengali), ગુજરાતી (Gujarati)

---

## Why this exists

Many vegetable buyers and sellers cannot read English, and most price apps assume they can.
This project removes English from the whole experience:

- Language buttons are written in each language's own script.
- Vegetables are chosen by tapping a picture or button, so no typing is needed.
- Every reply is shown in the chosen language **and** read aloud (ElevenLabs text-to-speech).

---

## How it works

```
prices.csv (market data)
      │
      ├── price_insight()  → today's price + change vs last 7 days
      │
      ├── translations (STRINGS, ITEMS, LANG_NAMES)
      │
      ├── ElevenLabs TTS   → spoken audio in the user's language
      │
      ├── Telegram bot  (Colab, python-telegram-bot)
      └── Website       (Flask + one HTML page)
```

**Price logic** (`price_insight`):
1. Filter the data for the chosen vegetable (and market, on the website).
2. Average `price_per_kg` for each date.
3. `today` = the latest date's average. `avg7` = average of the last 7 dates.
4. `change = (today - avg7) / avg7 × 100`
5. Above **+10%** → "price is high", below **−10%** → "price is low", otherwise "normal".

---

## Data format

`prices.csv` has one row per vegetable, per market, per date. The columns used are:

| Column | Meaning |
|--------|---------|
| `date` | Date of the price |
| `market` | Market name (used for the website's market dropdown) |
| `commodity` | Vegetable name, e.g. `Tomato` |
| `price_per_kg` | Price in ₹ per kg |

Other columns (`state`, `district`, `variety`, `grade`, quintal prices, …) are kept but not required.

---

## Project structure (website)

```
mandi-bot/
├── app.py              # Flask backend: price API + ElevenLabs voice API
├── translations.py     # LANG_NAMES, STRINGS, ITEMS (exported from the notebook)
├── prices.csv          # Price data (exported from the notebook)
├── requirements.txt    # flask, gunicorn, elevenlabs, pandas
├── templates/
│   └── index.html      # The web page (language buttons, market, vegetable cards)
└── audio_cache/        # Generated mp3 files (created automatically, do not upload)
```

---

## Part 1 — Telegram bot (Google Colab)

### Requirements
- A Telegram bot token from **@BotFather**
- An **ElevenLabs** API key and a voice ID
- Colab **Secrets** (🔑 icon on the left): add the Telegram token and the ElevenLabs key

### Notebook cells, in order
1. Install and import: `python-telegram-bot`, `elevenlabs`, `nest_asyncio`, `pandas`.
2. Load the price data into `df`.
3. Define `price_insight(df, commodity)`.
4. Define `LANG_NAMES`, `ITEMS` and `STRINGS` (every language needs all six keys:
   `welcome`, `price`, `high`, `low`, `normal`, `nodata`).
5. Define `eleven_voice(text, path)` that saves ElevenLabs audio to an mp3.
6. Run the **check cell** so every language prints `OK`.
7. Run the **bot cell**. It must be the last cell, because `run_polling()` keeps running.

### Using the bot
1. Send `/start` and tap your language.
2. Tap a vegetable button (or type its name in any language).
3. You get the price text and a voice message.
4. Send `/lang` to change language.

### Notes
- The bot only works while the Colab cell is running ("Executing").
- Only one copy of the bot can run at a time. Stop old cells (◼) before restarting.
- If you see `'set' object is not subscriptable`, `STRINGS` still has `{...}` placeholders.

---

## Part 2 — Website

### Step 1: Export from the notebook
Stop the bot cell, then run:

```python
EMOJI = {"Tomato": "🍅", "Onion": "🧅", "Potato": "🥔"}   # add more vegetables here

with open("translations.py", "w", encoding="utf-8") as f:
    f.write("LANG_NAMES = " + repr(LANG_NAMES) + "\n\n")
    f.write("STRINGS = " + repr(STRINGS) + "\n\n")
    items = {k: {**v, "emoji": EMOJI.get(k, "🥬")} for k, v in ITEMS.items()}
    f.write("ITEMS = " + repr(items) + "\n")

df.to_csv("prices.csv", index=False)

from google.colab import files
files.download("translations.py")
files.download("prices.csv")
```

Put both files in the `mandi-bot` folder, replacing the existing `translations.py`.

### Step 2: Run locally (Windows)
Open a terminal inside the `mandi-bot` folder (type `cmd` in the folder's address bar):

```
pip install -r requirements.txt
set ELEVEN_API_KEY=your_elevenlabs_key
set ELEVEN_VOICE_ID=your_voice_id
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.
(On macOS/Linux use `export ELEVEN_API_KEY=...` instead of `set`.)

### Step 3: Use the site
1. Tap your language.
2. Choose your market from the dropdown.
3. Tap a vegetable. The price, trend arrow and advice appear, and the voice plays.
4. Tap the speaker button to hear it again.

### API endpoints
| Endpoint | Purpose |
|----------|---------|
| `GET /` | The web page |
| `GET /api/config?lang=ta` | Languages, markets, vegetable names and welcome text |
| `GET /api/price?item=Tomato&area=Azadpur&lang=hi` | Price text, trend and spoken text |
| `GET /api/speak?text=...` | mp3 audio from ElevenLabs (cached by text) |

---

## Part 3 — Deploy online (GitHub + Render)

### Upload to GitHub
1. Create a repository on github.com.
2. **Add file → Upload files**, then drag in: `app.py`, `translations.py`, `prices.csv`,
   `requirements.txt` and the `templates` folder.
3. Do **not** upload `audio_cache`, `__pycache__`, or any file containing a key.
4. Click **Commit changes**.

### Deploy on Render (free tier)
1. render.com → **New → Web Service** → connect the GitHub repo.
2. **Build command:** `pip install -r requirements.txt`
3. **Start command:** `gunicorn app:app`
4. **Environment** tab: add `ELEVEN_API_KEY` and `ELEVEN_VOICE_ID`.
5. Deploy, then open the `.onrender.com` link on a phone to test.

The free tier sleeps when idle, so the first load can take about 30 seconds. Open it once
before a demo. Generated audio is cleared when the service restarts, so some phrases may be
generated again.

---

## Adding a new vegetable
1. Add it to `ITEMS` in the notebook with a name in every language:
   `"Brinjal": {"en": "Brinjal", "ta": "கத்தரிக்காய்", ...}`
2. Add an emoji to `EMOJI` in the export cell.
3. Make sure the key matches the `commodity` value in the data (case does not matter).
4. Re-export `translations.py` and replace it in the website folder.

## Adding a new language
1. Add its code and name to `LANG_NAMES`.
2. Add all six strings to `STRINGS`.
3. Add the language to every vegetable in `ITEMS`.
4. Check the voice quality in ElevenLabs (`eleven_multilingual_v2` varies by language).

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `FileNotFoundError: prices.csv` | Copy `prices.csv` into the same folder as `app.py` |
| `'set' object is not subscriptable` | Replace `{...}` placeholders in `STRINGS` with real dictionaries |
| `KeyError` on a language | A string or vegetable name is missing for that language |
| Price shows but no voice | Check `ELEVEN_API_KEY` and `ELEVEN_VOICE_ID`; open `/api/speak?text=hello` to see the error |
| "No price available" | The vegetable name does not match the `commodity` column, or the market has no data for it |
| `Cannot close a running event loop` (Colab) | Runtime → Restart session, run all cells, start the bot cell last |
| `pip` or `python` not recognised | Install Python and tick "Add Python to PATH" during setup |

---

## Security
- Never put API keys or tokens in code, screenshots or GitHub. Use Colab Secrets locally
  and environment variables on the server.
- If a key was ever shown publicly, delete it and create a new one.

## Known limitations and ideas
- Market names are shown in English as they appear in the data. Mapping them to local-language names would help non-English users further.
- Translations should be checked by native speakers before real-world use.
- The voice reads the vegetable name and the high/low/normal message, not the exact number.
- Ideas: speak the price number, voice input for vegetable names, price trend charts, more vegetables.

## Tech stack
Python · Flask · pandas · python-telegram-bot · ElevenLabs text-to-speech · Google Colab · Render
