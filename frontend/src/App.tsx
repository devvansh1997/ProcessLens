import './App.css'
import { useState, useRef, useEffect, type FormEvent } from 'react'
import { RecordingRow, type Recording, type Flag, type Review } from './components/RecordingRow'
import { seekStart } from './utils/seekStart'

const api = 'http://localhost:8000'

function FlagReview({ flag, refresh }: { flag: Flag; refresh: () => void }) {
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (saving) return
    setSaving(true)
    setError('')
    try {
      const response = await fetch(`${api}/flags/${flag.id}/reviews`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))),
      })
      if (response.ok || response.status === 409) {
        refresh()
        return
      }
      throw new Error(`Review failed (HTTP ${response.status})`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Review failed')
      setSaving(false)
    }
  }

  if (flag.review) {
    const labels: Record<Review['decision'], string> = {
      confirmed: 'Confirmed', dismissed: 'Dismissed', uncertain: 'Uncertain',
    }
    return <p>Completed · {labels[flag.review.decision]} · {flag.review.reviewer} — {flag.review.reason}</p>
  }

  return (
    <form onSubmit={submit}>
      <label>Reviewer <input required pattern=".*\S.*" name="reviewer" /></label>
      <label>Reason <input required pattern=".*\S.*" name="reason" /></label>
      <label>Decision
        <select name="decision" required defaultValue="">
          <option value="" disabled>Choose a decision</option>
          <option value="confirmed">Confirmed</option>
          <option value="dismissed">Dismissed</option>
          <option value="uncertain">Uncertain</option>
        </select>
      </label>
      <button disabled={saving}>Save final review</button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}

function App() {
  const [recordings, setRecordings] = useState<Recording[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [revision, setRevision] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const videoRef = useRef<HTMLVideoElement>(null)
  const recording = recordings.find(row => row.id === selectedId)
  const refresh = () => setRevision(n => n + 1)

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    async function loadQueue() {
      setLoading(true)
      setError('')
      try {
        const response = await fetch(`${api}/recordings`, { signal })
        if (!response.ok) throw new Error(`HTTP error: ${response.status}`)
        const data: Recording[] = await response.json()
        if (!signal.aborted) setRecordings(data)
      } catch (err) {
        if (!signal.aborted) setError(err instanceof Error ? err.message : 'Request failed')
      } finally {
        if (!signal.aborted) setLoading(false)
      }
    }
    loadQueue()
    return () => controller.abort()
  }, [revision])

  function jumpToFlag(timestamp: number) {
    const video = videoRef.current
    if (!video || !Number.isFinite(video.duration)) return
    video.currentTime = seekStart(timestamp, 3, video.duration)
  }

  function renderDetails() {
    if (!recording) return <p>No recording selected.</p>
    const hasVideo = recording.id === 23309
    return (
      <section>
        <h3>{recording.station_name}</h3>
        <p>{recording.filename}</p>
        {hasVideo
          ? <video ref={videoRef} src="/videos/sample.mp4" controls width={640} />
          : <p>No video recording available.</p>}
        {recording.flags.length === 0 && <p>No flags for this recording.</p>}
        {recording.flags.map(flag => (
          <article key={flag.id}>
            <h3>{flag.description}</h3>
            <p>{flag.source} · {flag.timestamp}s</p>
            {hasVideo && <button onClick={() => jumpToFlag(flag.timestamp)}>Jump to event</button>}
            <FlagReview flag={flag} refresh={refresh} />
          </article>
        ))}
      </section>
    )
  }

  return (
    <main>
      <h1>ProcessLens</h1>
      <h2>Recording Review Dashboard</h2>
      <p>Review uploaded recordings and investigate potential missed packing steps.</p>
      {loading && <p>Loading recordings...</p>}
      {error && <p role="alert">{error} <button onClick={refresh}>Retry</button></p>}
      {recordings.map(row => <RecordingRow key={row.id} recording={row} onSelect={setSelectedId} />)}
      <h2>Selected Recording</h2>
      {renderDetails()}
    </main>
  )
}

export default App
