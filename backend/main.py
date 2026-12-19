"""Andaaz Se - backend API (FastAPI).

Flow: frontend uploads a recording -> we transcribe it -> the agent
builds a recipe -> frontend shows the recipe card + Cook Mode.

Storage is in-memory for the hackathon demo.
TODO (AWS): save uploads to S3, recipes to DynamoDB.
"""

import os
import sys
import uuid

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from ai_agent.agent import build_recipe
from video_processing.transcribe import align, transcribe

app = FastAPI(title="Andaaz Se API")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

recipes = {}  # id -> recipe dict


@app.get("/")
def health():
    return {"status": "ok", "recipes": len(recipes)}


@app.post("/upload")
async def upload(file: UploadFile = None, title: str = "Dadi's Recipe"):
    """Accept a recording (or nothing, for the sample) and make a recipe."""
    path = None
    if file is not None:
        path = f"/tmp/{uuid.uuid4()}_{file.filename}"
        with open(path, "wb") as f:
            f.write(await file.read())

    segments = align(transcribe(path))
    recipe = build_recipe(segments, title=title)
    recipe["id"] = uuid.uuid4().hex[:8]
    recipe["transcript"] = segments
    recipes[recipe["id"]] = recipe
    return recipe


@app.get("/recipes")
def list_recipes():
    return [{"id": r["id"], "title": r["title"]} for r in recipes.values()]


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: str):
    return recipes.get(recipe_id, {"error": "not found"})


# Run: uvicorn main:app --reload --port 8000
