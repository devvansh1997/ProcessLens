from typing import Literal, Protocol
import json
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

FIXTURE_DIR = Path(__file__).parent / "fixtures"

class Prediction(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False
    )
    timestamp: float = Field(ge=0)
    prediction: Literal["normal", "incorrect_assembly"]
    score: float = Field(ge=0, le=1)

class Predictor(Protocol):
    def predict(self, recording_id: int) -> list[Prediction]: ...

class MockInferenceService:
    def __init__(self, fixture_dir: Path = FIXTURE_DIR):
        self.fixture_dir = fixture_dir

    def predict(self, recording_id: int) -> list[Prediction]:

        # generate JSON file path for recording
        JSON_FP = self.fixture_dir / f"{recording_id}.json"

        # open and load json
        with open(JSON_FP, "r", encoding="utf-8") as file:
            prediction_data = json.load(file)

        # validate predictions
        val_preds = []
        for p in prediction_data:
            val_preds.append(Prediction.model_validate(p))

        # return validated preds
        return val_preds
        