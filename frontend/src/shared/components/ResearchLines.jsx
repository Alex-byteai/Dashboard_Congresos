import { CaretDown, X } from '@phosphor-icons/react';
import { LINES, CAREERS, careerLabel, careersForLine, linesOfCareer } from '../taxonomy';

const countLabel = (count, [singular, plural]) => `${count} ${count === 1 ? singular : plural}`;

// Browse a catalog by the ULima priority research lines (official names).
// A career select keeps only that career's lines. No line selected: a grid of the
// lines with how many items each has. One line selected: its full name, the careers
// linked to it and its sublines to narrow down.
// `lineCounts` / `sublineCounts` count items matching every other filter;
// `noun` is ['congreso', 'congresos'] or the equivalent for the module.
export default function ResearchLines({
    lineCounts,
    sublineCounts,
    carrera,
    lineas,
    sublineas,
    onSelectCareer,
    onSelectLine,
    onToggleSubline,
    noun
}) {
    const activeLine = lineas.length === 1 ? LINES.find(l => l.id === lineas[0]) : null;
    const visibleLines = carrera ? LINES.filter(l => linesOfCareer(carrera).includes(l.id)) : LINES;

    return (
        <section className="research-lines" aria-label="Líneas prioritarias de investigación">
            <div className="research-lines__header">
                <h2 className="research-lines__title">Líneas prioritarias de investigación</h2>

                <div className="research-lines__actions">
                    <label className="research-lines__career">
                        <span className="research-lines__career-label">Carrera</span>
                        <span className="research-lines__career-field">
                            <select value={carrera} onChange={e => onSelectCareer(e.target.value)}>
                                <option value="">Todas las carreras</option>
                                {CAREERS.map(c => (
                                    <option key={c.id} value={c.id}>{c.label}</option>
                                ))}
                            </select>
                            <CaretDown size={13} />
                        </span>
                    </label>

                    {activeLine && (
                        <button type="button" className="research-lines__reset" onClick={() => onSelectLine(null)}>
                            <X size={12} />
                            {carrera ? `Líneas de ${careerLabel(carrera)}` : 'Ver todas las líneas'}
                        </button>
                    )}
                </div>
            </div>

            {activeLine ? (
                <ActiveLine
                    line={activeLine}
                    count={lineCounts[activeLine.id] || 0}
                    sublineCounts={sublineCounts}
                    sublineas={sublineas}
                    carrera={carrera}
                    onSelectCareer={onSelectCareer}
                    onToggleSubline={onToggleSubline}
                    noun={noun}
                />
            ) : (
                <>
                    {carrera && (
                        <p className="research-lines__hint">
                            {visibleLines.length} líneas vinculadas a <strong>{careerLabel(carrera)}</strong>
                        </p>
                    )}
                    <div className="research-lines__grid">
                        {visibleLines.map(({ id, number, icon: Icon }) => {
                            const count = lineCounts[id] || 0;
                            return (
                                <button
                                    key={id}
                                    type="button"
                                    className="line-card"
                                    onClick={() => onSelectLine(id)}
                                    disabled={count === 0}
                                >
                                    <span className="line-card__icon"><Icon size={18} /></span>
                                    <span className="line-card__text">
                                        <span className="line-card__meta">Línea {number} · {countLabel(count, noun)}</span>
                                        <span className="line-card__name">{id}</span>
                                    </span>
                                </button>
                            );
                        })}
                    </div>
                </>
            )}
        </section>
    );
}

function ActiveLine({ line, count, sublineCounts, sublineas, carrera, onSelectCareer, onToggleSubline, noun }) {
    const Icon = line.icon;
    return (
        <div className="line-focus">
            <div className="line-focus__top">
                <span className="line-card__icon line-card__icon--active"><Icon size={20} /></span>
                <div>
                    <p className="line-card__meta">Línea {line.number} · {countLabel(count, noun)}</p>
                    <h3 className="line-focus__name">{line.id}</h3>
                </div>
            </div>

            <p className="line-focus__label">Carreras vinculadas</p>
            <div className="line-focus__chips">
                {careersForLine(line.id).map(({ id, label, icon: CareerIcon }) => (
                    <button
                        key={id}
                        type="button"
                        className={`career-chip ${carrera === id ? 'career-chip--active' : ''}`}
                        onClick={() => onSelectCareer(carrera === id ? '' : id)}
                        aria-pressed={carrera === id}
                    >
                        <CareerIcon size={14} />
                        <span>{label}</span>
                    </button>
                ))}
            </div>

            <p className="line-focus__label">Sublíneas</p>
            <div className="line-focus__chips">
                {line.sublineas.map(sublinea => {
                    const subCount = sublineCounts[sublinea] || 0;
                    const isActive = sublineas.includes(sublinea);
                    return (
                        <button
                            key={sublinea}
                            type="button"
                            className={`subline-chip ${isActive ? 'subline-chip--active' : ''}`}
                            onClick={() => onToggleSubline(sublinea)}
                            disabled={subCount === 0 && !isActive}
                            aria-pressed={isActive}
                        >
                            <span>{sublinea}</span>
                            <span className="subline-chip__count">{subCount}</span>
                        </button>
                    );
                })}
            </div>
        </div>
    );
}
