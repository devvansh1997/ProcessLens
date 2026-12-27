export type Review = {
  decision: 'confirmed' | 'dismissed' | 'uncertain'
  reason: string
  reviewer: string
  created_at: string
}

export type Flag = {
  id: number
  timestamp: number
  description: string
  source: string
  review: Review | null
}

export type Recording = {
  id: number
  station_name: string
  filename: string
  flags: Flag[]
}

type Props = {
  recording: Recording
  onSelect: (id: number) => void
}

export function RecordingRow({ recording, onSelect }: Props) {
  const total = recording.flags.length
  const done = recording.flags.filter(flag => flag.review !== null).length
  const status = !total ? 'No flags' : done === total ? 'Completed' : done ? 'In progress' : 'Pending'

  return (
    <article>
      <h2>{recording.station_name}</h2>
      <p>{recording.filename}</p>
      <p>{status} · {done}/{total} reviewed</p>
      <button onClick={() => onSelect(recording.id)}>Select recording</button>
    </article>
  )
}
