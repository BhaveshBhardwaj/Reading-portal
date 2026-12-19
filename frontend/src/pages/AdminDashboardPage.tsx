import { adminDashboard } from "../api/portal";
import { BarList, PagesChart } from "../components/Charts";
import { CountUp } from "../components/CountUp";
import { Loaded } from "../components/Common";
import { useResource } from "../hooks/useResource";

export function AdminDashboardPage() {
  const dashboard = useResource(adminDashboard);
  return (
    <section aria-labelledby="admin-dash-heading">
      <div className="page-head">
        <div>
          <h1 id="admin-dash-heading">Dashboard</h1>
          <p>How the portal is being used.</p>
        </div>
      </div>
      <Loaded resource={dashboard}>
        {(d) => (
          <>
            <dl className="stats">
              <div>
                <dt>Total users</dt>
                <dd>
                  <CountUp value={d.total_users} />
                </dd>
              </div>
              <div>
                <dt>Active users (7 days)</dt>
                <dd>
                  <CountUp value={d.active_users_7d} />
                </dd>
              </div>
              <div>
                <dt>Total books</dt>
                <dd>
                  <CountUp value={d.total_books} />
                </dd>
              </div>
              <div>
                <dt>Books being read</dt>
                <dd>
                  <CountUp value={d.books_being_read} />
                </dd>
              </div>
              <div>
                <dt>Books finished</dt>
                <dd>
                  <CountUp value={d.completed_books} />
                </dd>
              </div>
              <div>
                <dt>Page turns, all time</dt>
                <dd>
                  <CountUp value={d.total_page_turns} />
                </dd>
              </div>
              <div>
                <dt>Books sold</dt>
                <dd>
                  <CountUp value={d.purchases} />
                </dd>
              </div>
              <div>
                <dt>Revenue</dt>
                <dd>
                  <CountUp value={Math.round(d.revenue)} prefix="₹" />
                </dd>
              </div>
            </dl>
            <div className="two-col">
              <div>
                <h2>Pages read per day</h2>
                <PagesChart days={d.pages_per_day} label="Pages read per day, last 7 days" />
              </div>
              <div>
                <h2>Books by category</h2>
                <BarList
                  unit="books"
                  items={d.categories.map((c) => ({
                    key: c.category,
                    label: c.category,
                    value: c.books,
                  }))}
                />
              </div>
            </div>
            <h2>Most-read books</h2>
            {d.most_read.length === 0 ? (
              <p className="empty">No books have been opened yet.</p>
            ) : (
              <BarList
                unit="readers"
                items={d.most_read.map((m) => ({
                  key: String(m.book_id),
                  label: m.title,
                  value: m.readers,
                  note: `${m.page_turns} page turns`,
                }))}
              />
            )}
          </>
        )}
      </Loaded>
    </section>
  );
}
