# Online Reading Portal: assessment pack

## 1. Summary
A Kindle-style reading portal. Readers sign up, browse and search books, read page by page, and the server remembers the last page (so a new login or device resumes there). Admins manage books (with pages and optional chapters) and users, and see usage dashboards. Stack: Django 5.2 + Django REST Framework, React 19 + TypeScript (Vite), PostgreSQL. All data is in the database; nothing is stored in the browser.

## 2. Architecture and data flow
- Browser (React) calls `/api/...` on one origin (Vite proxy in development). Sessions are server-side (HttpOnly cookie); writes carry a CSRF header.
- Django apps: `accounts` (users, auth, admin users), `catalog` (books, pages, search, admin books), `reading` (library, progress, page-turn events), `engagement` (bookmarks, ratings), `dashboard` (reader and admin numbers).
- Flow of "resume": Open book -> `POST /api/books/{id}/open/` creates or updates the library entry and returns the saved page -> each Next/Previous -> `PUT /api/library/{id}/progress/` saves the page and logs one event -> dashboards read the entries and events.
- Roles are checked on the server on every request; Admins cannot use Reader endpoints and Readers cannot use Admin endpoints (a test walks every route to prove it).

## 3. Important decisions and trade-offs
See `ai_agent_assessment_kit/code/DECISION_LOG.md` (DEC-001 to DEC-032). Highlights: Django over Express/Next for built-in auth/ORM/migrations; server-side sessions over JWT; admin pages written as plain API + React (no Django admin); percent = floor(page/pages); "active user" = a page turn in the last 7 days; most-read = distinct readers who opened, then page turns, then title.

## 4. QA (Phase 8): what was run
- Backend: 306 tests on a throwaway PostgreSQL 17 container (auth, CSRF, roles route-by-route, validation, data isolation, cascades, pagination, search with `%`, `_`, quotes and HTML, dashboards with boundary dates, throttling, headers, odd requests). ruff, ruff format and mypy (strict) clean.
- Frontend: 36 component and client tests, ESLint, Prettier, tsc, production build; `npm audit`: 0 vulnerabilities.
- Live: a scripted run through the Vite proxy (17 of 17 checks, including resume after logout and a Django restart); the UI was used in the browser pane.
- Scans: no secrets in tracked files; no `localStorage`/`sessionStorage`/`innerHTML`/raw SQL in the source.
- Defects: logout false success (High, fixed), unbounded request body (Medium, fixed), no login throttle (Medium, fixed).
- **Not run / untested:** the cloud database (does not exist yet); Playwright and axe; two real browser profiles; 375 px and 1280 px layouts; GitHub Actions; `pip-audit`; a fresh-clone README run; load tests. This was a quick review, not a full security audit.
- **Remaining risks:** rate limiting is per process and by client address; the web app's own Content-Security-Policy must be set by whatever serves the static files; sign-up reveals whether an email exists; no email verification or password reset (out of scope); page text is shown as plain text, so books cannot contain formatting.

## 5. Run it
See README. Short version: set `DATABASE_URL` in `.env` (cloud PostgreSQL), `migrate`, `seed_admin`, optionally `seed_demo` (needs `DEMO_PASSWORD`), start Django and `npm run dev`.

## 6. Demo script (2 to 3 minutes)
1. Log in as the Admin (credentials in `.env`). Dashboard: totals, active users, most-read, pages per day.
2. Books -> New book: title, author, category, two pages (one with a chapter title). Save. Users: show the list (no passwords).
3. Log out. Log in as a demo Reader. Home shows Continue reading with "Page X of Y, Z%".
4. Browse: search a title, add a book, open it, press Next twice (arrow keys also work), bookmark a page, rate the book.
5. Log out, log in again, Resume: same page. (Optional: second browser profile.)
6. Dashboard: completed / in progress / pending, total pages, progress bars. Finish with the Admin dashboard showing the new activity.

## 7. Likely questions
- *Why is the page saved on the server?* So it survives logout and works across devices; the browser stores nothing.
- *How do you stop one user reading another's data?* Every Reader query is filtered by the signed-in user; foreign ids return 404; a test hits every route as the wrong role.
- *What if two clicks race?* The client sends one save at a time and only the newest page; the server's last write wins.
- *What if the book gets shorter?* Resume clamps to the last page; bookmarks past the end are removed.
- *Is it production ready?* No: see limitations below.

## 8. Limitations and next steps
Cloud database setup and a run against it; Playwright and accessibility scan; shared-cache rate limiting; page CSP on the host; email verification and password reset; book import from files; reader font and theme settings.
