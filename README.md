# Mandi Bot website

## Run locally
    pip install -r requirements.txt
    export ELEVEN_API_KEY="your_elevenlabs_key"
    export ELEVEN_VOICE_ID="your_voice_id"
    python app.py          # open http://127.0.0.1:5000

On Windows PowerShell use:  $env:ELEVEN_API_KEY="..."

## Deploy on Render (free)
1. Push this folder to a GitHub repo.
2. Render > New > Web Service > connect the repo.
3. Build command:  pip install -r requirements.txt
4. Start command:  gunicorn app:app
5. Environment tab: add ELEVEN_API_KEY and ELEVEN_VOICE_ID.
