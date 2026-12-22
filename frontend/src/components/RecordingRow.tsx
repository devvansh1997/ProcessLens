export type Recording = {
    id: number,
    station_name: string,
    filename: string,
    review_decision: 'pending' | 'confirmed' | 'dismissed' | 'uncertain'
}

const review_labels = {
  pending: 'Awaiting review',
  confirmed: 'Deviation confirmed',
  dismissed: 'Dismissed',
  uncertain: 'Needs further review',
}

export function RecordingRow({recording}: {recording: Recording}) {
    return (
            <div key={recording.id}>
            <h2>{recording.station_name}</h2>
            <p>{recording.filename}</p>
            <p>{review_labels[recording.review_decision]}</p>
            </div>
    )
}