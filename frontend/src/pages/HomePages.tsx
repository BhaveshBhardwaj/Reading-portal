import { Link } from "react-router";

import { listLibrary } from "../api/portal";
import { useAuth } from "../auth/AuthContext";
import { Cover, Loaded, ProgressBar } from "../components/Common";
import { useResource } from "../hooks/useResource";

const loadReading = (signal: AbortSignal) => listLibrary(signal, "READING");

export function ReaderHomePage() {
  const { state } = useAuth();
  const name = state.status === "authenticated" ? state.user.name : "";
  const reading = useResource(loadReading);
  return (
    <section aria-labelledby="home-heading">
      <div className="page-head">
        <div>
          <h1 id="home-heading">Welcome back, {name}</h1>
          <p>Pick up where you stopped, or find your next book.</p>
        </div>
        <Link className="button" to="/books">
          Browse books
        </Link>
      </div>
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
                  <p>
                    Add a book to your library and open it. It will appear here with a Resume
                    button.
                  </p>
                  <div className="actions">
                    <Link className="button" to="/books">
                      Browse books
                    </Link>
                  </div>
                </div>
              </div>
            );
          }
          return (
            <>
              <div className="featured">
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
                  <div className="actions">
                    <Link className="button" to={`/read/${first.book_id}`}>
                      Resume on page {first.last_page}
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
    </section>
  );
}

export function NotFoundPage() {
  return (
    <section aria-labelledby="not-found-heading">
      <h1 id="not-found-heading">Page not found</h1>
      <p>
        <Link to="/">Go home</Link>
      </p>
    </section>
  );
}
