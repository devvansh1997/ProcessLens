from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from database import (
    AlreadyReviewed,
    claim_recording,
    get_recordings,
    init_db,
    insert_review,
    mark_failed,
    save_events,
)
from inference import MockInferenceService
from postprocessing import generate_events


class ReviewRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    decision: Literal["confirmed", "dismissed", "uncertain"]
    reason: str = Field(min_length=1)
    reviewer: str = Field(min_length=1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/recordings")
def list_recordings():
    return get_recordings()


@app.get("/recordings/{recording_id}")
def get_recording(recording_id: int):
    rows = get_recordings(recording_id)
    if not rows:
        raise HTTPException(status_code=404, detail="Recording not found")
    return rows[0]


@app.post("/flags/{flag_id}/reviews", status_code=201)
def create_review(flag_id: int, review: ReviewRequest):
    try:
        saved = insert_review(flag_id, **review.model_dump())
    except AlreadyReviewed:
        raise HTTPException(status_code=409, detail="Flag already reviewed") from None
    if saved is None:
        raise HTTPException(status_code=404, detail="Flag not found")
    return saved


inference_service = MockInferenceService()


@app.post("/recordings/{recording_id}/analyze")
def analyze_recording(recording_id: int):
    recording = get_recording(recording_id)
    if recording["processing_status"] == "completed":
        return recording

    if not claim_recording(recording_id):
        # Another request may have finished since our first read.
        recording = get_recording(recording_id)
        if recording["processing_status"] == "completed":
            return recording
        if recording["flags"]:
            raise HTTPException(
                status_code=409,
                detail="Preloaded flags are protected. Start with PROCESSLENS_MODE=analysis.",
            )
        raise HTTPException(status_code=409, detail="Recording is already processing")

    try:
        predictions = inference_service.predict(recording_id)
        events = generate_events(predictions)
        save_events(recording_id, events)
    except Exception as exc:
        mark_failed(recording_id)
        raise HTTPException(status_code=500, detail="Recording processing failed") from exc

    return get_recording(recording_id)
