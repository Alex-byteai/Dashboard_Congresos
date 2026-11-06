import { useState } from 'react';
import { linesOfCareer } from '../taxonomy';

// Filter state shared by the catalog modules (congresos, revistas).
// `carrera` limits results to that career's research lines; `lineas` (one line)
// narrows further, and any line change clears the dependent `sublineas`.
// `emptyFilters` must be a stable object (defined at module level); it is also
// what `resetFilters` returns to. `overrides` only seed the first render.
export default function useCatalogFilters(emptyFilters, overrides) {
    const [filters, setFilters] = useState(() => ({ ...emptyFilters, ...overrides }));

    // Keeps the selected line if it belongs to the new career (or the career is cleared)
    const selectCareer = (careerId) => setFilters(prev => {
        const keepLine = !careerId || prev.lineas.every(l => linesOfCareer(careerId).includes(l));
        return { ...prev, carrera: careerId, ...(keepLine ? {} : { lineas: [], sublineas: [] }) };
    });

    // `null` or clicking the active line clears the selection.
    const selectLine = (line) => setFilters(prev => {
        const isOnlyActive = prev.lineas.length === 1 && prev.lineas[0] === line;
        return { ...prev, lineas: line && !isOnlyActive ? [line] : [], sublineas: [] };
    });

    const removeLine = (line) => setFilters(prev => ({
        ...prev,
        lineas: prev.lineas.filter(l => l !== line),
        sublineas: []
    }));

    const toggleSubline = (sublinea) => setFilters(prev => ({
        ...prev,
        sublineas: prev.sublineas.includes(sublinea)
            ? prev.sublineas.filter(s => s !== sublinea)
            : [...prev.sublineas, sublinea]
    }));

    const resetFilters = () => setFilters(emptyFilters);

    // One per list item and per non-empty value: the same count as SidebarFilter's tags
    const activeCount = Object.values(filters).reduce(
        (count, value) => count + (Array.isArray(value) ? value.length : value ? 1 : 0),
        0
    );

    return {
        filters, setFilters, activeCount,
        selectCareer, selectLine, removeLine, toggleSubline, resetFilters
    };
}

// Lines a catalog item must belong to: the selected line, else the career's lines
// (empty = no restriction).
export const lineConstraint = ({ lineas, carrera }) =>
    lineas.length > 0 ? lineas : carrera ? linesOfCareer(carrera) : [];
