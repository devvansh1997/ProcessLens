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

export function RecordingRow({recordings}: {recordings: Recording[]}) {
    return (
        <div>
            {recordings.map((r) => (
                <div key={r.id}>
                <h2>{r.station_name}</h2>
                <p>{r.filename}</p>
                <p>{review_labels[r.review_decision]}</p>
                </div>
            ))}
        </div>
    )
}