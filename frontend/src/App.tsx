import './App.css'
import { useState, useRef, useEffect } from 'react'
import { RecordingRow, type Recording } from './components/RecordingRow'
import { seekStart } from './utils/seekStart'

// Recording Type extension
type RecordingDetails = Recording & {
  flag: {
    timestamp: number,
    reason: string,
    source: string
  }
}
// sample data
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
    filename: 'station_02_28fps.mp4',
    review_decision: "dismissed",
  },
  {
    id: 37761,
    station_name: 'Station 01',
    filename: 'station_01_package_002992.mp4',
    review_decision: "confirmed",
  },
]

function App() {
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const videoRef = useRef<HTMLVideoElement>(null)
  const [recording, setRecording] = useState<RecordingDetails | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function jumpToFlag(timestamp: number) {
    const video = videoRef.current
    if (!video || !Number.isFinite(video.duration)) return

    // calculate the safe timestamp
    const target = seekStart(timestamp, 3, video.duration)
    video.currentTime = target
  }

  useEffect(() => {
    if (selectedId === null) return
    const controller = new AbortController()
    const { signal } = controller

    async function fetchRecording() {
      setLoading(true)
      setError(null)
      setRecording(null)

      try {
        const response = await fetch(
          `http://localhost:8000/recordings/${selectedId}`,
          { signal }
        )
        if (!response.ok) throw new Error(`HTTP error: ${response.status}`)

        const data: RecordingDetails = await response.json()
        if (!signal.aborted) setRecording(data)
      } catch (error) {
        if (!signal.aborted) {
          setError(error instanceof Error ? error.message : 'Unknown error')
        }
      } finally {
        if (!signal.aborted) setLoading(false)
      }
    }

    fetchRecording()
    return () => controller.abort()
  }, [selectedId])

  function renderDetails() {
    if (selectedId === null) return <p>No recording selected.</p>
    if (loading) return <p>Loading recording...</p>
    if (error) return <p role="alert">{error}</p>
    if (!recording || recording.id !== selectedId) return null

    const { flag } = recording
    const hasVideo = recording.id === 23309

    return (
      <div>
        <h3>{recording.station_name}</h3>
        <p>{recording.filename}</p>
        <p>{recording.review_decision}</p>
        {!hasVideo && <p>No video recording available.</p>}
        {hasVideo && (
          <>
            <video ref={videoRef} src="/videos/sample.mp4" controls width={640} />
            <p>{flag.source}</p>
            <h3>{flag.reason}</h3>
            <p>Timestamp: {flag.timestamp}s</p>
            <button onClick={() => jumpToFlag(flag.timestamp)}>Jump to event</button>
          </>
        )}
      </div>
    )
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
      {renderDetails()}
    </main>
  )
}

export default App
