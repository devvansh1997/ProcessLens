import './App.css'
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

  return (
    <main>
      <h1>ProcessLens</h1>
      <h2>
        Recording Review Dashboard
      </h2>
      <p>
        Review uploaded recording and investigate potential missed packing steps.
      </p>
      {
        sample_recording.map((r) => 
          <div key={r.id}>
            <RecordingRow recording={r} />
          </div>
        )
      }
    </main>
  )
}

export default App
