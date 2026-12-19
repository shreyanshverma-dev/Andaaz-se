"""Andaaz Se - AI agent.

Turns a transcript of Dadi cooking into a recipe a first-timer can follow.
The tricky part is phrases like "thoda sa ghee" - we convert them to grams,
attach a confidence score, and flag the ones Dadi should confirm.

TODO (AWS): replace the rule-based logic below with a Strands Agent that
calls a model on Bedrock. The input/output shape stays the same.
"""

# Rough kitchen conversions, tuned for Indian home cooking.
ANDAAZ_TO_GRAMS = {
    "thoda sa": (10, 0.55),
    "thodi si": (10, 0.55),
    "ek mutthi": (40, 0.7),
    "ek katori": (150, 0.8),
    "aadhi katori": (75, 0.75),
    "ek chamach": (15, 0.9),
    "chhota chamach": (5, 0.9),
    "ek chutki": (1, 0.6),
    "swad anusar": (5, 0.4),
}

# Visual cues worth keeping as checkpoints in Cook Mode.
CUE_WORDS = ["rang", "khushboo", "tel chhod", "gाढ़ा", "gaadha",
             "ubal", "naram", "sunahra", "chipak"]


def convert_quantity(phrase, ingredient=""):
    """'thoda sa' + 'ghee' -> (grams, confidence)."""
    phrase = phrase.strip().lower()
    for key, (grams, conf) in ANDAAZ_TO_GRAMS.items():
        if key in phrase:
            # Liquids like milk/oil weigh about the same per katori,
            # but a mutthi of flour is lighter than a mutthi of rice.
            if ingredient in ("atta", "maida") and "mutthi" in key:
                grams = 30
            return grams, conf
    return None, 0.0


def extract_cues(segments):
    """Pick out the 'look at this' moments from the transcript."""
    cues = []
    for seg in segments:
        text = seg["text"].lower()
        if any(word in text for word in CUE_WORDS):
            cues.append({"time": seg["start"], "cue": seg["text"].strip()})
    return cues


def build_recipe(segments, title="Dadi's Recipe"):
    """segments: [{start, end, text}] -> recipe dict for the frontend."""
    ingredients, steps, ask_dadi = [], [], []

    for seg in segments:
        text = seg["text"].strip()
        steps.append({"time": seg["start"], "text": text})

        for phrase in ANDAAZ_TO_GRAMS:
            if phrase in text.lower():
                grams, conf = convert_quantity(phrase)
                item = {
                    "said": phrase,
                    "grams": grams,
                    "confidence": conf,
                    "at": seg["start"],
                }
                ingredients.append(item)
                # Low confidence = don't guess, ask Dadi.
                if conf < 0.65:
                    ask_dadi.append(item)

    return {
        "title": title,
        "ingredients": ingredients,
        "steps": steps,
        "cues": extract_cues(segments),
        "ask_dadi": ask_dadi,
    }


if __name__ == "__main__":
    demo = [
        {"start": 0, "end": 6, "text": "Pehle ek katori doodh garam karo"},
        {"start": 6, "end": 12, "text": "Ab thoda sa ghee daalo, rang sunahra hona chahiye"},
        {"start": 12, "end": 18, "text": "Namak swad anusar, jab tel chhod de to band kar do"},
    ]
    import json
    print(json.dumps(build_recipe(demo, "Gajar ka Halwa"), indent=2, ensure_ascii=False))
