import { LINES } from '../taxonomy';

const MAX_VISIBLE = 2;

// Priority lines a congress or journal belongs to, with their official names, most relevant
// first (`lineIds` comes ordered). Lines in `activeLines` (the current filter) are highlighted
// and listed before the rest.
export default function LineTags({ lineIds, activeLines = [] }) {
    const lines = lineIds
        .map(id => LINES.find(l => l.id === id))
        .filter(Boolean)
        .sort((a, b) => activeLines.includes(b.id) - activeLines.includes(a.id));
    if (lines.length === 0) return null;

    const hidden = lines.slice(MAX_VISIBLE);
    return (
        <ul className="card-event__lines" aria-label="Líneas prioritarias de investigación">
            {lines.slice(0, MAX_VISIBLE).map(({ id, number }) => (
                <li key={id} className={`card-event__line ${activeLines.includes(id) ? 'card-event__line--active' : ''}`}>
                    <span className="card-event__line-num">{number}</span>
                    <span>{id}</span>
                </li>
            ))}
            {hidden.length > 0 && (
                <li
                    className="card-event__lines-more"
                    title={hidden.map(l => `${l.number}. ${l.id}`).join('\n')}
                >
                    +{hidden.length} {hidden.length === 1 ? 'línea' : 'líneas'} más
                </li>
            )}
        </ul>
    );
}
