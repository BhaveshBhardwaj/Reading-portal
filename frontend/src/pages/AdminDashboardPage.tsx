import { adminDashboard } from "../api/portal";
import type { AdminDashboard } from "../api/portal";
import { Loaded } from "../components/Common";
import { useResource } from "../hooks/useResource";

const W = 560;
const H = 180;

/** Pages read per day, as plain SVG bars. Every bar has a text value, so it is not colour-only. */
function PagesChart({ days }: { days: AdminDashboard["pages_per_day"] }) {
  const max = Math.max(1, ...days.map((d) => d.pages));
  const slot = W / days.length;
  if (days.every((d) => d.pages === 0)) {
    return <p>No reading activity in the last 7 days.</p>;
  }
  return (
    <svg
      viewBox={`0 0 ${W} ${H + 40}`}
      role="img"
      aria-label="Pages read per day, last 7 days"
      className="chart"
    >
      <defs>
        <linearGradient id="bar-gradient" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#ec4899" />
          <stop offset="100%" stopColor="#8b5cf6" />
        </linearGradient>
      </defs>
      {days.map((d, i) => {
        const h = (d.pages / max) * H;
        return (
          <g key={d.date}>
            <rect x={i * slot + 8} y={H - h + 16} width={slot - 16} height={h} />
            <text x={i * slot + slot / 2} y={H - h + 10} textAnchor="middle" fontSize="12">
              {d.pages}
            </text>
            <text x={i * slot + slot / 2} y={H + 34} textAnchor="middle" fontSize="11">
              {d.date.slice(5)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

function MostReadChart({ items }: { items: AdminDashboard["most_read"] }) {
  if (items.length === 0) {
    return <p>No books have been opened yet.</p>;
  }
  const max = Math.max(1, ...items.map((m) => m.readers));
  return (
    <ol className="bars">
      {items.map((m) => (
        <li key={m.book_id}>
          <span>{m.title}</span>
          <svg viewBox="0 0 200 14" role="img" aria-label={`${m.readers} readers`} className="bar">
            <rect width={(m.readers / max) * 200} height="14" />
          </svg>
          <span>
            {m.readers} reader{m.readers === 1 ? "" : "s"}, {m.page_turns} page turns
          </span>
        </li>
      ))}
    </ol>
  );
}

export function AdminDashboardPage() {
  const dashboard = useResource(adminDashboard);
  return (
    <section aria-labelledby="admin-dash-heading">
      <h1 id="admin-dash-heading">Dashboard</h1>
      <Loaded resource={dashboard}>
        {(d) => (
          <>
            <dl className="stats">
              <div>
                <dt>Total users</dt>
                <dd>{d.total_users}</dd>
              </div>
              <div>
                <dt>Active users (7 days)</dt>
                <dd>{d.active_users_7d}</dd>
              </div>
              <div>
                <dt>Total books</dt>
                <dd>{d.total_books}</dd>
              </div>
              <div>
                <dt>Books being read</dt>
                <dd>{d.books_being_read}</dd>
              </div>
            </dl>
            <h2>Pages read per day</h2>
            <PagesChart days={d.pages_per_day} />
            <h2>Most-read books</h2>
            <MostReadChart items={d.most_read} />
          </>
        )}
      </Loaded>
    </section>
  );
}
