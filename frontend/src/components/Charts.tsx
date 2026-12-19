type Day = { date: string; pages: number };

const W = 560;
const H = 170;

function weekday(iso: string): string {
  return new Date(`${iso}T12:00:00`).toLocaleDateString("en", { weekday: "short" });
}

/** Pages per day as plain SVG bars. Every bar has its value as text, so it is not colour-only. */
export function PagesChart({ days, label }: { days: Day[]; label: string }) {
  const max = Math.max(1, ...days.map((d) => d.pages));
  const slot = W / Math.max(1, days.length);
  if (days.every((d) => d.pages === 0)) {
    return <p className="empty">No reading activity in the last 7 days.</p>;
  }
  return (
    <svg viewBox={`0 0 ${W} ${H + 44}`} role="img" aria-label={label} className="chart">
      {[0.25, 0.5, 0.75, 1].map((f) => (
        <line key={f} x1="0" x2={W} y1={H - f * H + 22} y2={H - f * H + 22} className="grid" />
      ))}
      {days.map((d, i) => {
        const h = (d.pages / max) * H;
        return (
          <g key={d.date} className="bar-col" style={{ animationDelay: `${i * 60}ms` }}>
            <rect x={i * slot + 12} y={H - h + 22} width={slot - 24} height={h} rx="5" />
            <text x={i * slot + slot / 2} y={H - h + 14} textAnchor="middle" fontSize="12">
              {d.pages}
            </text>
            <text x={i * slot + slot / 2} y={H + 40} textAnchor="middle" fontSize="12">
              {weekday(d.date)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

/** A labelled horizontal bar per item, for rankings and breakdowns. */
export function BarList({
  items,
  unit,
}: {
  items: { key: string; label: string; value: number; note?: string }[];
  unit: string;
}) {
  const max = Math.max(1, ...items.map((i) => i.value));
  return (
    <ol className="barlist">
      {items.map((item) => (
        <li key={item.key}>
          <div className="barlist-head">
            <span>{item.label}</span>
            <strong>
              {item.value} {unit}
            </strong>
          </div>
          <div className="barlist-track" aria-hidden="true">
            <div className="barlist-fill" style={{ width: `${(item.value / max) * 100}%` }} />
          </div>
          {item.note !== undefined ? <small>{item.note}</small> : null}
        </li>
      ))}
    </ol>
  );
}
