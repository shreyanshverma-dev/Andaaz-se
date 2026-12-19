"""Andaaz Se - frontend (Streamlit).

Upload Dadi's cooking recording, get a recipe card with quantities in
grams, confirm the doubtful ones, then cook step by step.

Run: streamlit run app.py   (backend on http://localhost:8000)
If the backend is not running, it falls back to the sample recipe so
the UI can still be shown.
"""

import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st

st.set_page_config(page_title="Andaaz Se", page_icon="🥕")

# --- Team credits -----------------------------------------------------
st.markdown("### 🥕 Andaaz Se")
st.caption("Built by **Team Kinetics** — Shreyansh Verma · Vishnu Sharma · "
           "Arpit Tiwari · Tanmay Gupta")
st.write("Record Dadi cooking. We turn her *andaaz* into a recipe "
         "a first-timer can follow.")
st.divider()

# --- Upload -----------------------------------------------------------
title = st.text_input("Dish name", "Gajar ka Halwa")
uploaded = st.file_uploader("Dadi's recording (audio/video)",
                            type=["mp3", "wav", "mp4", "m4a"])

if st.button("Make my recipe", type="primary"):
    recipe = None
    try:
        import requests
        files = {"file": (uploaded.name, uploaded.getvalue())} if uploaded else None
        r = requests.post("http://localhost:8000/upload",
                          params={"title": title}, files=files, timeout=120)
        recipe = r.json()
    except Exception:
        # Backend offline -> run the pipeline locally on the sample.
        from ai_agent.agent import build_recipe
        from video_processing.transcribe import align, transcribe
        recipe = build_recipe(align(transcribe()), title=title)
        st.info("Backend not running, showing the sample recipe.")
    st.session_state["recipe"] = recipe

recipe = st.session_state.get("recipe")
if not recipe:
    st.stop()

# --- Recipe card ------------------------------------------------------
st.header(recipe["title"])

st.subheader("Ingredients (andaaz → grams)")
for ing in recipe["ingredients"]:
    st.write(f"- Dadi said **“{ing['said']}”** → about **{ing['grams']} g** "
             f"(confidence {int(ing['confidence'] * 100)}%)")

if recipe["ask_dadi"]:
    st.subheader("🙏 Ask Dadi")
    st.write("These quantities are a guess. Confirm them with her:")
    for item in recipe["ask_dadi"]:
        st.checkbox(f"“{item['said']}” = {item['grams']} g?",
                    key=f"ask_{item['at']}")

if recipe["cues"]:
    st.subheader("👀 Watch for")
    for cue in recipe["cues"]:
        st.write(f"- At {cue['time']:.0f}s: {cue['cue']}")

# --- Cook Mode --------------------------------------------------------
st.subheader("🍳 Cook Mode")
step_no = st.session_state.get("step", 0)
steps = recipe["steps"]
if steps:
    st.progress((step_no + 1) / len(steps))
    st.write(f"**Step {step_no + 1}/{len(steps)}** — {steps[step_no]['text']}")
    col1, col2 = st.columns(2)
    if col1.button("← Back") and step_no > 0:
        st.session_state["step"] = step_no - 1
        st.rerun()
    if col2.button("Done, next →") and step_no < len(steps) - 1:
        st.session_state["step"] = step_no + 1
        st.rerun()
