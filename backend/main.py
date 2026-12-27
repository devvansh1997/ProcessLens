from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from database import AlreadyReviewed, get_recordings, init_db, insert_review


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
