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
      <div className="hero">
        <h1 id="home-heading">Welcome back, {name}</h1>
        <p>Your next chapter is waiting. Pick up where you stopped, or find something new.</p>
        <div className="actions">
          <Link className="button" to="/books">
            Browse books
          </Link>
          <Link className="button" to="/dashboard">
            My reading stats
          </Link>
        </div>
      </div>
      <h2>Continue reading</h2>
      <Loaded resource={reading}>
        {(items) =>
          items.length === 0 ? (
            <p>
              You are not reading anything yet. <Link to="/books">Browse books</Link> to start.
            </p>
          ) : (
            <ul className="cards">
              {items.map((item) => (
                <li key={item.book_id} className="card">
                  <Cover url={item.cover_url} title={item.title} />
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
          )
        }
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
