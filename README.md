# Andaaz Se 🥕

**Team Kinetics** — Shreyansh Verma · Vishnu Sharma · Arpit Tiwari · Tanmay Gupta

Dadi cooks by *andaaz* — "thoda sa ghee", "jab rang aa jaye". None of that survives in a written recipe. Andaaz Se records her cooking, transcribes what she says with timestamps, and turns it into a recipe a first-timer can actually follow: quantities in grams, visual cues as checkpoints, and the doubtful amounts flagged so you can ask her instead of guessing.

## How it works

```text
Recording ──► video_processing ──► ai_agent ──► backend ──► frontend
               (transcribe +       (andaaz →      (FastAPI)   (Streamlit:
                timestamps)         grams, cues,               recipe card
                                    ask-Dadi flags)            + Cook Mode)
```

Planned AWS stack: **S3** (recording storage) → **Amazon Transcribe** (speech to text) → **Strands Agents** (recipe building). The prototype runs the same pipeline locally — Whisper for transcription and a rule-based agent — with TODOs marking exactly where AWS plugs in.

## The four parts

| Folder | What it does |
|---|---|
| `frontend/` | Streamlit UI: upload, recipe card, Ask Dadi, Cook Mode |
| `backend/` | FastAPI API connecting upload → transcript → recipe |
| `ai_agent/` | Converts "thoda sa" to grams, confidence, cues, flags |
| `video_processing/` | Transcription + timestamp alignment |

## Run it

```bash
pip install streamlit fastapi uvicorn requests  # faster-whisper optional

cd backend && uvicorn main:app --reload --port 8000  # terminal 1
cd frontend && streamlit run app.py                   # terminal 2
```

No recording handy? Just hit **"Make my recipe"** — it runs on a sample gajar ka halwa transcript.

Each folder has its own README with details.
