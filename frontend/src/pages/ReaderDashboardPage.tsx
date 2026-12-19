import { readerDashboard } from "../api/portal";
import { Loaded, ProgressBar } from "../components/Common";
import { useResource } from "../hooks/useResource";

export function ReaderDashboardPage() {
  const dashboard = useResource(readerDashboard);
  return (
    <section aria-labelledby="dash-heading">
      <h1 id="dash-heading">Your reading</h1>
      <Loaded resource={dashboard}>
        {(d) => (
          <>
            <dl className="stats">
              <div>
                <dt>Completed</dt>
                <dd>{d.completed}</dd>
              </div>
              <div>
                <dt>In progress</dt>
                <dd>{d.in_progress}</dd>
              </div>
              <div>
                <dt>Pending</dt>
                <dd>{d.pending}</dd>
              </div>
              <div>
                <dt>Total pages read</dt>
                <dd>{d.total_pages_read}</dd>
              </div>
            </dl>
            {d.books.length === 0 ? (
              <p>Add books to your library to see your progress here.</p>
            ) : (
              <ul className="plain">
                {d.books.map((b) => (
                  <li key={b.book_id}>
                    <strong>{b.title}</strong>
                    <ProgressBar percent={b.percent} page={b.last_page} pages={b.page_count} />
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
