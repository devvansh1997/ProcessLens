import './App.css'
import { useState } from 'react'
import { RecordingRow, type Recording } from './components/RecordingRow'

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

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null)

  const selectedRecording = sample_recording.find(
    (r) => r.id === selectedId
  )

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
        </div>
      ) : (
        <p>No recording selected.</p>
      )}
    </main>
  )
}

export default App
