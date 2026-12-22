export type Recording = {
  id: number
  station_name: string
  filename: string
  review_decision: 'pending' | 'confirmed' | 'dismissed' | 'uncertain'
}

type Props = {
  recording_data: Recording
  onSelect: (id: number) => void
}

const review_labels = {
  pending: 'Awaiting review',
  confirmed: 'Deviation confirmed',
  dismissed: 'Dismissed',
  uncertain: 'Needs further review',
}

export function RecordingRow({ recording_data, onSelect }: Props) {
    return <button onClick={() => onSelect(recording_data.id)}>
        <div key={recording_data.id}>
        <h2>{recording_data.station_name}</h2>
        <p>{recording_data.filename}</p>
        <p>{review_labels[recording_data.review_decision]}</p>
        </div>
    </button>
}