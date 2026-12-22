import './App.css'
import { useState, useRef } from 'react'
import { RecordingRow, type Recording } from './components/RecordingRow'
import { seekStart } from './utils/seekStart'

const sample_recording: Recording[] = [
  {
    id: 23309,
    station_name: 'Station 01',
    filename: 'station_01_122026.mp4',
    review_decision: "pending",
  },
  {
    id: 88643,
    station_name: 'Station 02',
    filename: 'station_02_122026.mp4',
    review_decision: "dismissed",
  },
  {
    id: 37761,
    station_name: 'Station 01',
    filename: 'station_01_122126.mp4',
    review_decision: "confirmed",
  },
]

const sampleFlag = {
  timestamp: 18,
  reason: "Possible missing leaflet",
  source: "Simulated finding"
}

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const videoRef = useRef<HTMLVideoElement>(null)
  const selectedRecording = sample_recording.find(
    (r) => r.id === selectedId
  )

  function jumpToFlag(timestamp: number) {
    const video = videoRef.current
    if (!video || !Number.isFinite(video.duration)) return

    // calculate the safe timestamp
    const target = seekStart(timestamp, 3, video.duration)
    video.currentTime = target
  }

  return (
    <main>
      <h1>ProcessLens</h1>
      <h2>Recording Review Dashboard</h2>

      <p>
        Review uploaded recordings and investigate potential missed packing steps.
      </p>

      {sample_recording.map((r) => (
        <RecordingRow
          key={r.id}
          recording_data={r}
          onSelect={setSelectedId}
        />
      ))}

      <h2>Selected Recording</h2>

      {selectedRecording ? (
        <div>
          <h3>{selectedRecording.station_name}</h3>
          <p>{selectedRecording.filename}</p>
          <p>{selectedRecording.review_decision}</p>
          {selectedRecording.id === 23309 ? (
            <>
            <video
            ref={videoRef}
            src='/videos/sample.mp4' 
            controls 
            width={640} />
            <p>{sampleFlag.source}</p>
            <h3>{sampleFlag.reason}</h3>
            <p>Timestamp: {sampleFlag.timestamp}</p>
            <button onClick={() => {jumpToFlag(sampleFlag.timestamp)}}>
              Jump to event
            </button>
            </>
          ) : <p>No Video Recording</p>}
          
        </div>
      ) : (
        <p>No recording selected.</p>
      )}
    </main>
  )
}

export default App
