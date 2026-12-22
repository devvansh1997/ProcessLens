from fastapi import FastAPI, HTTPException

recordings_data = {
    23309: {
        "id": 23309,
        "station_name": "Station 01",
        "filename": "station_01_122026.mp4",
        "review_decision": "pending",
        "flag": {
            "timestamp": 18,
            "reason": "Possible missing leaflet",
            "source": "Simulated finding"
        }
    }
}

app = FastAPI()

@app.get("/recordings/{recording_id}")
def get_recording(recording_id: int):
    if recording_id not in recordings_data:
        raise HTTPException(
            status_code=404,
            detail="Recording not found"
        )
    return recordings_data[recording_id]