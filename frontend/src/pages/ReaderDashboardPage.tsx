import { Link } from "react-router";

import { readerDashboard } from "../api/portal";
import { PagesChart } from "../components/Charts";
import { Cover, Loaded, ProgressBar } from "../components/Common";
import { CountUp } from "../components/CountUp";
import { useResource } from "../hooks/useResource";

export function ReaderDashboardPage() {
  const dashboard = useResource(readerDashboard);
  return (
    <section aria-labelledby="dash-heading">
      <div className="page-head">
        <div>
          <h1 id="dash-heading">My reading</h1>
          <p>Your progress, pages and streak.</p>
        </div>
      </div>
      <Loaded resource={dashboard}>
        {(d) => (
          <>
            <dl className="stats">
              <div>
                <dt>Completed</dt>
                <dd>
                  <CountUp value={d.completed} />
                </dd>
              </div>
              <div>
                <dt>In progress</dt>
                <dd>
                  <CountUp value={d.in_progress} />
                </dd>
              </div>
              <div>
                <dt>Pending</dt>
                <dd>
                  <CountUp value={d.pending} />
                </dd>
              </div>
              <div>
                <dt>Total pages read</dt>
                <dd>
                  <CountUp value={d.total_pages_read} />
                </dd>
              </div>
              <div>
                <dt>Reading streak</dt>
                <dd>
                  <CountUp value={d.streak_days} />
                  <small> {d.streak_days === 1 ? "day" : "days"}</small>
                </dd>
              </div>
            </dl>
            <h2>Pages turned this week</h2>
            <PagesChart days={d.pages_per_day} label="Pages you turned per day, last 7 days" />
            <h2>Your books</h2>
            {d.books.length === 0 ? (
              <p className="empty">
                Nothing here yet. <Link to="/books">Browse books</Link> and add one.
              </p>
            ) : (
              <ul className="cards">
                {d.books.map((b) => (
                  <li key={b.book_id} className="card">
                    <Cover url={b.cover_url} title={b.title} author={b.author} />
                    <div>
                      <h3>
                        <Link to={`/books/${b.book_id}`}>{b.title}</Link>
                      </h3>
                      <p>{b.author}</p>
                      <ProgressBar percent={b.percent} page={b.last_page} pages={b.page_count} />
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </Loaded>
    </section>
  );
}
