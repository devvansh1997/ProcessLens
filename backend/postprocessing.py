from pydantic import BaseModel
from inference import Prediction

class DetectedEvent(BaseModel):
    start_time: float
    end_time: float
    peak_score: float
    peak_timestamp: float
    description: str

def create_event(current: list[Prediction]) -> DetectedEvent:
    # highest pred score
    peak = max(current, key=lambda p: p.score)

    event = DetectedEvent(
        start_time=current[0].timestamp,
        end_time=current[-1].timestamp,
        peak_score=peak.score,
        peak_timestamp=peak.timestamp,
        description="Potential incorrect assembly"
    )

    return event

def generate_events(
        predictions: list[Prediction],
        threshold: float = 0.80,
        max_gap: float = 1.0,
        min_count: int = 3
) -> list[DetectedEvent]:
    # final return lists
    events = []
    current = []

    # Prediction object
    # timestamp: float,
    # prediction: Literal['normal', 'incorrect_assembly'],
    # score: float

    for p in predictions:
        # checking qualification rule
        qualifies = p.prediction == "incorrect_assembly" and p.score >= threshold

        # checking temporal gap from prev pred
        gap = current and p.timestamp - current[-1].timestamp > max_gap

        # close prev sequence as necessary
        if not qualifies or gap:
            # checking min count
            if len(current) >= min_count:
                events.append(create_event(current))
            # reset current
            current = []

        if qualifies:
            current.append(p)

    if len(current) >= min_count:
        events.append(create_event(current))

    return events

if __name__ == "__main__":
    from inference import MockInferenceService

    service = MockInferenceService()
    predictions = service.predict(23309)
    events = generate_events(predictions)

    for event in events:
        print(event.model_dump())