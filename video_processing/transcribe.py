"""Andaaz Se - video/audio processing.

Takes Dadi's cooking recording and returns timestamped transcript
segments, so the agent can line up what she says with what she does.

Right now: local Whisper (faster-whisper) if installed, else a small
sample transcript so the rest of the app can be demoed end to end.

TODO (AWS): upload the file to S3 and run Amazon Transcribe instead.
Only transcribe() changes; the segment format stays [{start, end, text}].
"""

SAMPLE = [
    {"start": 0, "end": 7, "text": "Gajar ko kaddukas kar lo, phir ek katori doodh daalo"},
    {"start": 7, "end": 15, "text": "Thoda sa ghee daalo aur chalate raho"},
    {"start": 15, "end": 23, "text": "Jab rang sunahra ho jaye aur khushboo aaye, cheeni daal do"},
    {"start": 23, "end": 30, "text": "Ek mutthi kaju, namak swad anusar. Tel chhod de to taiyaar hai"},
]


def transcribe(path=None, language="hi"):
    """Return timestamped segments for an audio/video file."""
    if not path:
        return SAMPLE
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper not installed, using sample transcript")
        return SAMPLE

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(path, language=language)
    return [
        {"start": round(s.start, 1), "end": round(s.end, 1), "text": s.text.strip()}
        for s in segments
    ]


def align(segments, duration=None):
    """Sort segments and drop empties/overlaps before the agent sees them."""
    clean = [s for s in segments if s["text"]]
    clean.sort(key=lambda s: s["start"])
    for i in range(len(clean) - 1):
        if clean[i]["end"] > clean[i + 1]["start"]:
            clean[i]["end"] = clean[i + 1]["start"]
    return clean


if __name__ == "__main__":
    for seg in align(transcribe()):
        print(f"[{seg['start']:>5.1f}s] {seg['text']}")
