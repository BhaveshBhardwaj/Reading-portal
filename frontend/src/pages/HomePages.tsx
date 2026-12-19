import { Link } from "react-router";

import { listBooks, listLibrary, readerDashboard } from "../api/portal";
import { useAuth } from "../auth/AuthContext";
import { Cover, Loaded, ProgressBar } from "../components/Common";
import { CountUp } from "../components/CountUp";
import { useResource } from "../hooks/useResource";

const loadReading = (signal: AbortSignal) => listLibrary(signal, "READING");
const loadDiscover = (signal: AbortSignal) => listBooks({}, signal);

function greeting(): string {
  const hour = new Date().getHours();
  if (hour < 5) {
    return "Still up";
  }
  if (hour < 12) {
    return "Good morning";
  }
  if (hour < 18) {
    return "Good afternoon";
  }
  return "Good evening";
}

function Stats() {
  const stats = useResource(readerDashboard);
  if (stats.data === null) {
    return null;
  }
  const d = stats.data;
  return (
    <dl className="stats stats-compact">
      <div>
        <dt>Pages read</dt>
        <dd>
          <CountUp value={d.total_pages_read} />
        </dd>
      </div>
      <div>
        <dt>Finished</dt>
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
        <dt>Streak</dt>
        <dd>
          <CountUp value={d.streak_days} />
          <small> {d.streak_days === 1 ? "day" : "days"}</small>
        </dd>
      </div>
    </dl>
  );
}

function Discover() {
  const books = useResource(loadDiscover);
  const fresh = (books.data?.results ?? []).filter((b) => !b.in_library);
  if (fresh.length === 0) {
    return null;
  }
  return (
    <>
      <div className="row-head">
        <h2>Discover</h2>
        <Link to="/books">See all books</Link>
      </div>
      <ul className="shelf-row">
        {fresh.map((b) => (
          <li key={b.id}>
            <Link to={`/books/${b.id}`} className="shelf-item">
              <Cover url={b.cover_url} title={b.title} author={b.author} />
              <span className="shelf-title">{b.title}</span>
              <span className="shelf-meta">{b.author}</span>
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}

export function ReaderHomePage() {
  const { state } = useAuth();
  const name = state.status === "authenticated" ? (state.user.name.split(" ")[0] ?? "") : "";
  const reading = useResource(loadReading);
  return (
    <section aria-labelledby="home-heading">
      <div className="page-head">
        <div>
          <h1 id="home-heading">
            {greeting()}, {name}
          </h1>
          <p>Pick up where you stopped, or find your next book.</p>
        </div>
        <Link className="button" to="/books">
          Browse books
        </Link>
      </div>
      <Stats />
      <h2 className="visually-hidden">Continue reading</h2>
      <Loaded resource={reading}>
        {(items) => {
          const [first, ...rest] = items;
          if (first === undefined) {
            return (
              <div className="featured">
                <div>
                  <p className="eyebrow">Nothing in progress</p>
                  <h2>Start your first book</h2>
                  <p>Open any book below. It will appear here with a Resume button.</p>
                </div>
              </div>
            );
          }
          return (
            <>
              <div className="featured">
                {first.cover_url !== "" ? (
                  <img
                    className="featured-backdrop"
                    src={first.cover_url}
                    alt=""
                    aria-hidden="true"
                  />
                ) : null}
                <Cover url={first.cover_url} title={first.title} author={first.author} large />
                <div>
                  <p className="eyebrow">Continue reading</p>
                  <h2>{first.title}</h2>
                  <p>{first.author}</p>
                  <ProgressBar
                    percent={first.percent}
                    page={first.last_page}
                    pages={first.page_count}
                  />
                  <p className="hint">
                    About{" "}
                    {Math.max(1, Math.round(((first.page_count - first.last_page) * 2300) / 1000))}{" "}
                    min left at an easy pace.
                  </p>
                  <div className="actions">
                    <Link className="button" to={`/read/${first.book_id}`}>
                      Resume on page {first.last_page}
                    </Link>
                    <Link className="button-quiet" to={`/books/${first.book_id}`}>
                      Book details
                    </Link>
                  </div>
                </div>
              </div>
              {rest.length > 0 ? (
                <>
                  <h2>Also in progress</h2>
                  <ul className="cards">
                    {rest.map((item) => (
                      <li key={item.book_id} className="card">
                        <Cover url={item.cover_url} title={item.title} author={item.author} />
                        <div>
                          <h3>{item.title}</h3>
                          <p>{item.author}</p>
                          <ProgressBar
                            percent={item.percent}
                            page={item.last_page}
                            pages={item.page_count}
                          />
                          <Link className="button" to={`/read/${item.book_id}`}>
                            Resume
                          </Link>
                        </div>
                      </li>
                    ))}
                  </ul>
                </>
              ) : null}
            </>
          );
        }}
      </Loaded>
      <Discover />
    </section>
  );
}

export function NotFoundPage() {
  return (
    <section aria-labelledby="not-found-heading">
      <h1 id="not-found-heading">Page not found</h1>
      <p>
        That address does not exist. <Link to="/">Go to the home page</Link>.
      </p>
    </section>
  );
}
