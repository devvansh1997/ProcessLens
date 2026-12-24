from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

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
        },
    88643: {
            "id": 88643,
            "station_name": "Station 02",
            "filename": "station_02_28fps.mp4",
            "review_decision": "dismissed",
            "flag": {
                "timestamp": 5,
                "reason": "Missed return label",
                "source": "Camera event"
            }
        },
    37761: {
            "id": 37761,
            "station_name": "Station 01",
            "filename": "station_01_package_002992.mp4",
            "review_decision": "confirmed",
            "flag": {
                "timestamp": 21,
                "reason": "Broken packaging content",
                "source": "Flagged by staff"
            }
        },
}

app = FastAPI()

# register the middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"]
)

@app.get("/recordings/{recording_id}")
def get_recording(recording_id: int):
    if recording_id not in recordings_data:
        raise HTTPException(
            status_code=404,
            detail="Recording not found"
        )
    return recordings_data[recording_id]