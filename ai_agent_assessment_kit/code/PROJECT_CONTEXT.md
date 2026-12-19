# Project Context

Keep this file current between AI-agent iterations. Do not put secrets here.
Distinguish verified facts from assumptions.

> **Phase status:** Phase 0 (inspect) done. Phase 1 (requirements) **ACCEPTED**
> by the user on 2026-12-19 ("Approve defaults"): requirements FR/NFR/BR, the
> acceptance criteria and assumptions A-01 to A-12 stand as written. No
> application code exists yet. No stack is chosen yet (Phase 3).
> Phase 2 (feasibility and planning) is **APPROVED** by the user on 2026-12-19
> ("Approve plan"): see "Feasibility assessment", "Task plan", "MVP",
> "Definition of Done" and "Deferred" below. The user did not state elapsed
> time, so the plan is sized against the full 180 minutes.
> Phase 3 (design) is **APPROVED** by the user on 2026-12-19. The user first
> rejected my Django+SQLite design and chose Next.js with schedule option A, then
> asked me to reconsider with no time limits. On 2026-12-19 the user approved
> **Django + DRF + React + cloud PostgreSQL** ("Approve Django stack"). That
> supersedes the Next.js design and the 230-minute plan: see "Revision R2" and
> "Design (Phase 3, Django + DRF + React)". The plan has **no clock**; it runs in
> milestones M0 to M15, each ending in a gate.
> Phase 4 (project skeleton = milestone M0) was **built on 2026-12-19 and awaits the user's
> review**. Everything that can run without a cloud database was run and passed (see
> "Verification evidence"). Still blocked: connecting to the cloud database (the user has
> not created `.env`), so the M0 gate is **partly met**. The skeleton is not committed.
> Items tagged `[A-xx]` are accepted assumptions; `[Q-xx]` questions are
> resolved in "Assumptions and open questions" below.

## Overview
- Project name: Online Reading Portal (Kindle-style). GitHub repo: `BhaveshBhardwaj/Reading-portal` (was empty when linked).
- Problem statement: Simple reading sites forget where the reader stopped, so the reader has to find the page again each time. Build a web portal where users read books online page by page, with progress remembered on the server.
- Target users: **Reader** (browses, reads, tracks own progress) and **Admin** (manages books and users, watches portal usage).
- Main user outcome: A Reader opens a book and lands on the page they left, even after logout or on another device.
- Time budget: none. The assignment says 3 hours, but on 2026-12-19 the user asked me to plan with no time limits (A-14); work is organised in gated milestones (Revision R2, DEC-024). AI tools are allowed.

### Users and goals
| User | Goals |
|---|---|
| Reader | Find a book; read it page by page; resume exactly where they stopped on any device; see what they are reading and how far along they are; keep bookmarks and ratings |
| Admin | Keep the catalog and user accounts correct; see how much the portal is used and which books are popular |

## Requirements (ACCEPTED 2026-12-19; checkboxes mean "implemented and verified", all still open)

### Must (every numbered item in the assignment is nominally Must; see slice order in "MVP")
**Auth and roles**
- [x] FR-001: Public sign-up (name, email, password) creates a **Reader**. [A-01]
- [x] FR-002: Login with email + password; failure message does not reveal whether the email exists.
- [x] FR-003: Logout ends the session.
- [x] FR-004: Two roles, Admin and Reader. Every protected action is authorized on the server. Admins cannot use reader features and Readers cannot use admin features. [A-04]
- [x] FR-005: The first Admin is created by seed/config, never by public sign-up. [A-01]

**Books (Admin)**
- [x] FR-006: Create a book: title, author, category, cover image, content as ordered pages (at least 1). [A-02, A-03]
- [x] FR-007: View books (admin list and detail).
- [x] FR-008: Update book fields and its pages.
- [x] FR-009: Delete a book, with confirmation. Dependent data is removed (see BR-12).

**Users (Admin)**
- [x] FR-010: Create a user (name, email, password, role).
- [x] FR-011: View users (list and detail). Passwords and hashes are never shown.
- [x] FR-012: Update a user (name, email, role, optional new password).
- [x] FR-013: Delete a user, with confirmation. Their data is removed. An Admin cannot delete themself or remove the last Admin (BR-13).

**My Library (Reader)**
- [x] FR-014: Add a book to the library (no duplicates).
- [x] FR-015: View own library with status and progress.
- [x] FR-016: Update a book's status (Pending / Reading / Completed).
- [x] FR-017: Remove a book from the library, with confirmation (BR-12).

**Bookmarks and ratings (Reader)**
- [x] FR-018: Create a bookmark on a page of a book (optional note). [A-08]
- [x] FR-019: View own bookmarks (per book and across books).
- [x] FR-020: Update a bookmark (its note). [A-08]
- [x] FR-021: Delete a bookmark.
- [x] FR-022: Give a 1 to 5 rating to a book.
- [x] FR-023: Change that rating. (No rating delete: not requested.)

**Browse, search, read**
- [x] FR-024: Browse the catalog (paginated list with cover, title, author, category).
- [x] FR-025: Search by title or author; filter by category.
- [x] FR-026: Open a book and read one page at a time with Next and Previous.
- [x] FR-027: Save the current page on the server on every page change.
- [x] FR-028: Reopening a book resumes at the saved page, across logout, sessions and devices.
- [x] FR-029: Status updates automatically: first open moves Pending to Reading; reaching the last page moves to Completed (BR-03). [A-05]
- [x] FR-030: Reader home shows "Continue Reading": each Reading book with "page X of Y", percent complete, and a Resume action.

**Dashboards**
- [x] FR-031: Reader dashboard shows counts of Completed, In progress, Pending books.
- [x] FR-032: Reader dashboard shows total pages read (BR-06).
- [x] FR-033: Reader dashboard shows a progress bar per book.
- [x] FR-034: Admin dashboard shows total users, active users (read in last 7 days), total books, books currently being read.
- [x] FR-035: Admin dashboard shows most-read books (BR-08).
- [x] FR-036: Admin dashboard shows simple charts of reading activity (at least pages read per day for 7 days, and most-read books).

**Persistence**
- [x] FR-037: All data lives in a backend database and survives restarts.

### Should
- [x] FR-038: Seed/demo data: 1 Admin, 2 to 3 Readers, 6 to 8 books with page content, and 2 weeks of reading history so charts are not empty.
- [x] FR-039: Show each book's average rating and rating count.
- [x] FR-040: Admin search/filter on the books and users lists.
- [x] FR-041: Login rate limiting; password strength hint; "page X of Y" jump or keyboard arrows in the reader.
- [x] FR-042: Responsive, accessible layout (see NFR-008).
- [ ] FR-043 (new in R2, Should): optional chapter title on a page; a table of contents in the reader built from those titles; jump to a chapter or a page number.
> Revision R2 (2026-12-19) moved all Should items (FR-038 to FR-043) into scope; see "Scope changes in R2".

### Could / deferred
- [ ] Cover image **file upload** (MVP uses a URL, DEC-012).
- [ ] Chapter titles and a table of contents.
- [ ] Font size and light/dark reading theme.
- [ ] "Read again" for Completed books; reading streaks; admin book preview.
- [ ] Import books from .txt/.epub files. [Q-03]

### Out of scope
Payments, DRM, PDF/EPUB rendering, email verification, password-reset email, social login/OAuth, comments or social features, recommendations, offline mode, native mobile apps, real-time sync, public hosting, TLS setup, multi-language UI.

## Non-functional requirements
- NFR-001 Security: passwords hashed with Argon2id or bcrypt; no plaintext anywhere (DB, logs, API responses).
- NFR-002 Authorization: enforced server-side on every protected route; Readers can only read/write their own library, progress, bookmarks and ratings.
- NFR-003 Input safety: all input validated on the server; parameterized queries; book text rendered as escaped plain text (no HTML execution).
- NFR-004 Secrets: configuration through environment variables; `.env` ignored by Git; `.env.example` committed with no real values.
- NFR-005 Sessions: secure session mechanism (HttpOnly cookie or equivalent); CSRF protection if cookies are used.
- NFR-006 Performance (targets are my proposal, to be measured, not assumed): page turn visible in under 500 ms on a local run with seed data; list endpoints paginated and bounded.
- NFR-007 Reliability: a failed progress save is shown to the user, never silently dropped; errors use one consistent format and never expose stack traces.
- NFR-008 Usability/accessibility: works from 360 px phone width to desktop; Next/Previous reachable without horizontal scroll; form labels, keyboard operation, progress bars with a text value (not colour alone).
- NFR-009 Compatibility: runs locally on Windows 11 with documented commands; latest Chrome/Edge.
- NFR-010 Data integrity: foreign keys, unique constraints and cascades enforced by the database; versioned schema or migration script.
- NFR-011 Maintainability: lint, type-check (if applicable), tests and README commands that actually work (Rulebook sections 5, 8, 13).
- NFR-012 (added from the user's Phase 3 message, 2026-12-19) No persistent local data store: the database is in the cloud; no database file, Docker volume, uploaded file, log file or browser storage holds application data. The browser keeps only an HttpOnly session cookie. Any local test database is ephemeral. The exact reading of "no local storage" is confirmed in the design approval (section 11).
- NFR-013 (new in R2, Should) Operations: a health endpoint that reports database connectivity; CI on every push running lint, type-check and tests; separate development, staging and production databases; documented backup and restore; a runbook (Rulebook sections 11 and 12).

## Business rules
- BR-01 Roles are Admin and Reader. Public sign-up always creates a Reader; any `role` field in the request is ignored or rejected.
- BR-02 One library entry per (reader, book).
- BR-03 Status values: **Pending** (in library, never opened), **Reading**, **Completed**. Opening a Pending book sets Reading. Reaching the last page sets Completed. Going back afterwards does not undo Completed. The Reader may set any status manually; a manual change does **not** move the saved page. [A-05]
- BR-04 Last page is stored per (reader, book), range 1 to N pages. If the book has since shrunk, resume at page N.
- BR-05 Progress percent = floor(page / N x 100). Matches the assignment example (page 45 of 200 = 22%).
- BR-06 Total pages read = sum, over the Reader's library books, of the furthest page reached in each. [A-06]
- BR-07 Active user = at least one page-turn event in the last 7 days (rolling, UTC). [A-07]
- BR-08 Most-read books = ranked by distinct Readers who have opened the book, ties broken by total page-turn events, then title. [A-07]
- BR-09 "Books currently being read" = distinct books with at least one library entry in Reading status.
- BR-10 One rating per (reader, book), integer 1 to 5; giving a rating again replaces it.
- BR-11 One bookmark per (reader, book, page). [A-08]
- BR-12 Cascades: deleting a book removes its pages, library entries, progress, bookmarks, ratings, activity. Deleting a user removes all their data. Removing a book from a library removes that Reader's progress, bookmarks and rating for it. [A-09]
- BR-13 An Admin cannot delete their own account or demote/delete the last remaining Admin.
- BR-14 A Reader opening a book that is not in their library adds it automatically (status Reading). [A-05, Q-02]

## System boundaries, inputs and outputs
- **Inside the system:** browser UI, backend API, database, session handling, seed script.
- **Outside the system:** cover image hosts (images are loaded by URL), the user's browser. No email, payment or other third-party service.
- **Inputs:** sign-up/login forms; book form (title, author, category, cover URL, page text); user form; library actions; page-turn events; bookmark note; rating 1 to 5; search text and category.
- **Outputs:** catalog and search results; one page of book text with "Page X of Y"; library with status and progress; Continue Reading cards; reader and admin dashboards; charts.
- **Data entities (conceptual):** User, Book, Page, LibraryEntry (status, last page, furthest page), Bookmark, Rating, ReadingActivity (user, book, page, timestamp). The design is for Phase 3.

## User journeys
1. **Reader, core:** sign up, log in, browse or search, add a book (or open it directly), read with Next/Previous, log out, log in on another device, reopen the book, land on the same page, see it under Continue Reading with "page X of Y, Z%".
2. **Reader, tracking:** bookmark a page, rate the book, change the status, view the dashboard (counts, total pages, progress bars), remove a book.
3. **Admin:** log in, create a book with pages, edit and delete a book, create/update/delete a user, open the dashboard (counts, most-read, charts).

## Validation rules (limits are my proposal, [A-10])
| Field | Rule |
|---|---|
| name | required, 1 to 100 characters, trimmed |
| email | required, valid format, up to 254 characters, unique case-insensitively |
| password | required, 8 to 128 characters |
| role | Admin or Reader only; only an Admin can set it |
| title | required, 1 to 200 |
| author | required, 1 to 100 |
| category | required, 1 to 50 (free text; the filter list is built from existing values) |
| cover image | optional; absolute http(s) URL up to 2048 characters; a placeholder is shown if missing or broken |
| pages | at least 1 page; each page non-empty, up to 5,000 characters; at most 1,000 pages per book |
| page number | integer from 1 to the book's page count |
| rating | integer 1 to 5 |
| bookmark note | optional, up to 255 characters |
| status | Pending, Reading or Completed only |
| search text | up to 100 characters, treated as literal text |
| list paging | page size capped (for example 50) |

## Edge cases and failure scenarios
| Case | Expected behaviour |
|---|---|
| Duplicate email on sign-up/create/update | Rejected with a field message; nothing created |
| Wrong password or unknown email | Same generic error for both |
| Request without session / expired session | 401 and redirect to login; unsaved page turn shows an error |
| Reader calls an admin endpoint, or uses another user's id | 403 or 404; no data leaked |
| Add the same book twice | No duplicate (idempotent response) |
| Book deleted while a Reader is reading it | Reader sees a clear "book no longer available" message; no crash |
| Book edited to fewer pages than a Reader's saved page | Resume at the last available page |
| Book with exactly 1 page | Previous and Next both disabled; reaching it counts as Completed |
| Next on last page / Previous on first page | Button disabled; the API rejects out-of-range pages |
| Rapid Next/Previous clicks | After the burst, the stored page equals the page displayed; no backward jump from out-of-order saves |
| Same account on two devices at once | Last write wins; no error |
| Backend or DB unavailable during a page turn | Visible error; the user is not told it was saved |
| Search with no results, empty query, `%`, `'`, `<script>` | Empty-state message or literal match; no error, no injection |
| HTML or script in book text, title or note | Shown as literal text, never executed |
| Broken cover URL | Placeholder image |
| Admin deletes self / last Admin | Blocked with explanation |
| Rating 0, 6, 3.5, text | Rejected |
| Bookmark page out of range or duplicate | Rejected / no duplicate |
| Very large pasted book content | Rejected above the stated limits with a clear message |
| Empty database, new Reader, no Reading books | Empty states on home, library, dashboards (zeros, no crashes or NaN) |
| Admin dashboard with no activity | Charts show an empty state, not an error |

## Acceptance criteria
Status stays "Not tested" until a command was run and its result seen (Rulebook section 8).

| ID | Req | Criterion | Verification method | Status |
|---|---|---|---|---|
| AC-001 | FR-001 | Valid sign-up creates a Reader who can then log in | API test + manual | Passed (API tests + live run through the Vite proxy; UI component tests) |
| AC-002 | FR-001 | Duplicate email (any case), bad email format or password under 8 characters is rejected with a field message and creates nothing | API test | Passed (API tests; field messages shown in the UI tests) |
| AC-003 | BR-01 | Sign-up cannot create an Admin (role in the request is ignored or rejected) | API test | Passed (API test + live run: `role=ADMIN` in the body was ignored) |
| AC-004 | FR-002 | Valid login starts a session; wrong password and unknown email return the same error | API test | Passed (API tests + live run; identical answer for wrong password and unknown email) |
| AC-005 | FR-003 | After logout, protected pages and API calls return 401 or redirect to login, including via browser Back | API test + manual | Passed for the API (session deleted on the server; a copied cookie stops working); browser Back not tried in a real browser |
| AC-006 | FR-004 | Every protected endpoint returns 401 without a session; every admin endpoint returns 403 to a Reader | API test (route-by-route) | Partly: the guards, the 401 behaviour and a route sweep that fails if any route omits permissions are tested on the auth routes and on test-only role endpoints; re-checked as each real endpoint is added |
| AC-007 | FR-004 | Reader-only endpoints (library, bookmarks, ratings, progress) return 403 to an Admin | API test | Partly: Admin refused on a Reader-only guard (tested on a probe endpoint); re-checked on the real Reader endpoints |
| AC-008 | FR-005 | On a fresh database, the seed produces one Admin who can log in; credentials come from configuration documented in the README | Manual + DB check | Passed on a throwaway database (`seed_admin` creates one Admin who logs in; re-running changes nothing). Not run against the cloud database |
| AC-009 | FR-006,007 | Admin creates a book with all fields and 3 or more pages; it appears in the admin list and the catalog and survives a restart | Manual + API test | Passed (API tests; live run: created book, restart, still present). UI form tested by hand only through the API |
| AC-010 | FR-006 | Missing title/author/category, zero pages, over-limit text or a malformed cover URL is rejected | API test | Passed (automated API tests, throwaway DB) |
| AC-011 | FR-008 | Admin edits fields and page text; a Reader sees the change on the next load | Manual | Passed (automated API tests, throwaway DB) |
| AC-012 | FR-009, BR-12 | Admin deletes a book after confirmation; the book and its pages, entries, bookmarks, ratings and activity are gone; no orphan rows | Manual + DB check | Passed (automated API tests, throwaway DB) |
| AC-013 | FR-006 to 009 | A Reader cannot create, update or delete a book | API test | Passed (automated API tests, throwaway DB) |
| AC-014 | FR-010 | Admin creates a user with a chosen role; that user can log in | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-015 | FR-011 | User list, detail and API responses never contain a password or hash | API test + manual | Passed (automated API tests, throwaway DB) |
| AC-016 | FR-012 | Admin updates name, email, role and password; a duplicate email is rejected; the new password works and the old one does not | API test | Passed (automated API tests, throwaway DB) |
| AC-017 | FR-013, BR-12 | Admin deletes a Reader after confirmation; their data is gone, they cannot log in, and their open session no longer works | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-018 | BR-13 | Admin cannot delete themself or delete/demote the last Admin | API test | Passed (automated API tests, throwaway DB) |
| AC-019 | FR-014, BR-02 | Adding a book creates an entry with status Pending and 0% progress; adding it again does not create a duplicate | API test | Passed (automated API tests, throwaway DB) |
| AC-020 | FR-015, NFR-002 | The library lists only the caller's entries; another user's entry id returns 403 or 404 | API test | Passed (automated API tests, throwaway DB) |
| AC-021 | FR-016 | Status can be changed to Pending, Reading or Completed and persists; any other value is rejected | API test | Passed (automated API tests, throwaway DB) |
| AC-022 | FR-017, BR-12 | Removing a book deletes only that Reader's entry, progress, bookmarks and rating for it; other Readers are unaffected | Manual + DB check | Passed (automated API tests, throwaway DB) |
| AC-023 | FR-024 | The catalog shows cover, title, author, category; it is paginated with a capped page size | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-024 | FR-025 | Search matches title or author case-insensitively; the category filter works alone and combined; no results shows an empty state | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-025 | NFR-003 | Search text such as `' OR 1=1 --`, `%` and `<script>` is treated as literal text with no error | API test | Passed (automated API tests, throwaway DB) |
| AC-026 | FR-026 | A new Reader opening a book sees "Page 1 of N"; Next goes to 2; Previous returns to 1 | Manual + UI test | Passed (component tests: Page 1 of N, Next, Previous) and seen in the browser pane |
| AC-027 | FR-026 | Previous is disabled on page 1 and Next on the last page; the API rejects out-of-range pages | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-028 | FR-027 | Each page change is stored on the server (visible through the API or DB) without relying on browser storage | API test + DB check | Passed (automated API tests, throwaway DB) |
| AC-029 | FR-028 | After logout and login, and in a second browser profile with the same account, the book reopens on the last page | Manual (2 profiles) | Passed for the API (second session after logout and a Django restart resumed on the saved page). Not run with two real browser profiles |
| AC-030 | FR-027 | After 10 rapid Next clicks, reloading shows the page that was displayed last | Manual / UI test | Passed (component test: after a burst of clicks the last save equals the displayed page) |
| AC-031 | NFR-007 | If the save call fails (server stopped), the UI shows an error and does not claim the page was saved | Manual | Passed (component test: save failure shows an error and never says saved) |
| AC-032 | BR-03, FR-029 | First open moves Pending to Reading; reaching the last page sets Completed and 100%; going back does not revert it | API test + manual | Passed (automated API tests, throwaway DB) |
| AC-033 | BR-14 | Opening a book not in the library adds it with status Reading | API test | Passed (automated API tests, throwaway DB) |
| AC-034 | BR-04 | After an Admin cuts a book below a Reader's saved page, the Reader resumes at the last available page with no error | API test | Passed (automated API tests, throwaway DB) |
| AC-035 | NFR-003 | HTML typed into book text, title, author or note is displayed as text and never executed; an unknown book id shows a not-found page | Manual + API test | Passed (API tests store HTML unchanged; component test shows it as text). An unknown book id gives a clear message |
| AC-036 | FR-030, BR-05 | Home lists only Reading books with "page X of Y", floor percent (45 of 200 shows 22%), and a Resume button that opens that page; there is an empty state | Manual + API test | Partly: percent and Continue Reading list tested (API 45/200 = 22; component); Resume seen in the browser pane |
| AC-037 | FR-018,019 | A Reader bookmarks a page (with or without a note); it appears in the list and opens that page | Manual + API test | Passed (automated API tests, throwaway DB) |
| AC-038 | BR-11 | A duplicate bookmark or an out-of-range page is rejected | API test | Passed (automated API tests, throwaway DB) |
| AC-039 | FR-020,021 | A Reader can update a note and delete a bookmark; another user's bookmark id returns 403 or 404 | API test | Passed (automated API tests, throwaway DB) |
| AC-040 | FR-022,023, BR-10 | A rating of 1 to 5 is saved; changing it replaces the old one; 0, 6, 3.5 and text are rejected | API test | Passed (automated API tests, throwaway DB) |
| AC-041 | FR-022 | A rating persists after logout and login | Manual | Passed (API test: rating present after logout and login) |
| AC-042 | FR-031 | Completed, In progress and Pending counts match the library statuses for known seed data and sum to the library size | API test | Passed (automated API tests, throwaway DB) |
| AC-043 | FR-032, BR-06 | Total pages read matches a hand-computed value for known seed data; a new Reader shows 0 | API test | Passed (automated API tests, throwaway DB) |
| AC-044 | FR-033, NFR-008 | Each library book has a progress bar whose value equals its percent and which also shows "page X of Y" as text | Manual | Partly: progress bar with 'Page X of Y' text renders (component tests, browser pane); not measured with assistive tech |
| AC-045 | FR-034 | Total users and total books match direct DB counts; the dashboard is Admin-only | API test + DB check | Passed (API tests; live run: 4 users, 7 books) |
| AC-046 | FR-034, BR-07 | Active users counts a user with a page turn 6 days ago but not one at 8 days ago (boundary test with seeded events) | API test | Passed (automated API tests, throwaway DB) |
| AC-047 | FR-034, BR-09 | Books currently being read equals the number of distinct books with a Reading entry | API test | Passed (automated API tests, throwaway DB) |
| AC-048 | FR-035, BR-08 | Most-read list is ordered per BR-08, has a fixed top N, and ties are deterministic | API test | Passed (automated API tests, throwaway DB) |
| AC-049 | FR-036 | A pages-per-day chart for 7 days renders correct values for seed data and shows an empty state with no data; a most-read chart renders | Manual + API test | Partly: API values tested and live data returned; SVG charts built with a text value per bar; empty state in code; charts not visually checked at several sizes |
| AC-050 | FR-037 | After a server restart, users, books, library, progress, bookmarks and ratings are all still present | Manual | Passed on a throwaway DB (live run: Django restarted, data intact). Not run against the cloud database |
| AC-051 | NFR-001, NFR-004 | The DB holds only password hashes; `.env` is not tracked by Git; a scan of the repo finds no secrets | DB check + `git ls-files` + grep | Partly: Argon2id only, tests assert no hash in any API response; secrets scan clean; .env is git-ignored |
| AC-052 | NFR-008 | Reading, library and dashboard are usable at 375 px and 1280 px wide without horizontal scroll | Manual | Partly: layout seen at about 600 px in the browser pane; 375 and 1280 px not checked |
| AC-053 | NFR-011 | From a fresh clone, the README commands install, start, test and build the app | Manual dry run | Not run (needs a fresh clone) |
| AC-054 | NFR-012 | No database file, Docker volume or log file is created by running the app; the source has no `localStorage`, `sessionStorage` or file-write calls for application data; data written before a restart is still in the cloud database afterwards | Repo grep + file listing before and after a run + restart check | Partly: repo grep found no localStorage, sessionStorage or file writes; the test database is RAM-only |
| AC-055 | FR-043 | A book with chapter titles shows a table of contents; choosing a chapter opens its first page and saves progress; a book without titles shows no table of contents | Playwright + API test | Partly: chapter list and jump tested (API + component tests); no Playwright run |
| AC-056 | FR-041 | More than 10 login attempts per minute from one client return 429; a valid login works after the window | API test | Passed (API test: 4th login in a minute gets 429, then works after the window) |
| AC-057 | NFR-003 | Responses carry Content-Security-Policy, nosniff, frame-deny and referrer-policy headers; an end-to-end run logs no CSP violation | API test + Playwright | Partly: API test checks nosniff, frame-deny, referrer-policy and a CSP on API responses; the web page's own CSP is for the static host and was not set or tested |
| AC-058 | FR-039 | Average rating and rating count equal hand-computed values; a book with no ratings shows "No ratings yet" | API test | Passed (automated API tests, throwaway DB) |
| AC-059 | NFR-008 | An automated axe scan of the main pages reports no serious or critical violations; reading, turning and bookmarking work with the keyboard only | Playwright + axe + manual | Not tested (no axe scan; keyboard arrows tested in a component test) |
| AC-060 | NFR-013 | CI runs lint, type-check and tests on every push and passes | GitHub Actions run (needs a push) | Not run (CI workflow exists; it has not been seen running) |
| AC-061 | NFR-007, NFR-013 | The health endpoint returns 200 with the database up and 503 with it down; the UI shows a retry message when the API is unavailable | API test + Playwright | Passed for the API (503 with the database down, earlier run); UI shows a message (component test) |
| AC-062 | NFR-011 | The committed OpenAPI schema equals the generated one, and regenerating the frontend types produces no diff | CI check | Partly: schema regenerated and validated with no warnings; no CI diff check run |
| AC-063 | FR-040 | Admin search and filter narrow the books and users lists; special characters are treated as literal text | API test | Passed (automated API tests, throwaway DB) |

## Assumptions and open questions
**Assumptions** (accepted by the user on 2026-12-19; changing one later needs a note in DECISION_LOG.md):
- A-01 Login identifier is the **email**. Public sign-up creates Readers only; the first Admin comes from seed/config.
- A-02 A book is an ordered list of **pages**; "chapters" are not a separate structure in the MVP (DEC-008).
- A-03 Cover image is an **external URL** in the MVP, not a file upload (DEC-012).
- A-04 Admins manage the portal and do not have a library or reading features.
- A-05 Status is automatic by default (BR-03) and can be overridden by the Reader; opening a book auto-adds it to the library (BR-14).
- A-06 "Total pages read" = sum of the furthest page reached per book, not a count of page views.
- A-07 "Active user" and "most-read" use the definitions in BR-07 and BR-08.
- A-08 A bookmark is (book, page, optional note); the note is the only updatable part.
- A-09 Removing a book from a library also removes that Reader's progress, bookmarks and rating for it, after confirmation.
- A-10 Validation limits and the password minimum of 8 are my proposals; the assignment does not specify them.
- A-11 The app runs locally for the demo; the database is in the cloud, so the demo needs internet. Hosting the app itself in the cloud is not required (changed by the user's Phase 3 message; was "everything runs locally").
- A-12 Demo books use public-domain or self-written text so there is no copyright issue.
- A-13 (approved with the Phase 3 design, 2026-12-19) Day buckets for charts use the `Asia/Kolkata` time zone; timestamps are stored in UTC.
- A-14 (2026-12-19, user's instruction) There is no time limit; the assignment's 3 hours no longer binds. If a deadline returns, the plan is re-made.

**Questions and resolutions** (the user answered "Approve defaults", so each default below is the accepted answer):
- Q-01 Login identifier: **email** (RESOLVED, default).
- Q-02 Reading a book auto-adds it to the library (BR-14) (RESOLVED, default).
- Q-03 Admin enters book content as pasted text split into pages by a marker; no file import in the MVP (RESOLVED, default).
- Q-04 Admins do not read books; no preview in the MVP (RESOLVED, default).
- Q-05 "Active user" and "most-read" use the BR-07 and BR-08 definitions (RESOLVED, default).
- Q-06 The 3-hour budget: **superseded** by A-14 (no time limit).
- Q-07 Stack: **RESOLVED** (2026-12-19, "Approve Django stack"): Django 5.2 LTS + DRF + React (Vite, TypeScript) + PostgreSQL in the cloud; no local storage; Docker engine for an ephemeral test database. Earlier answers (Next.js, option A) are superseded.
- Q-08 Cloud provider: **Neon approved as the proposal** (2026-12-19). **Still open and blocking:** the user has not yet created the account; the user must put `DATABASE_URL` in a git-ignored `.env` themselves. I will not create the account or handle the credential.
- Q-09 Docker's role: **RESOLVED**: an ephemeral, volume-less PostgreSQL for automated tests only. Image download to be confirmed in M0.
- Q-10 Meaning of "no local storage" (NFR-012): **RESOLVED** as proposed in the design.
- Q-11 Schedule: **superseded** by the milestone plan in Revision R2 (no clock).
- Q-12 OneDrive: **RESOLVED with the proposed default**: Python virtual environment outside OneDrive and a `node_modules` junction pointing outside it, verified in M0; if that fails I will ask before moving the repo.
- Q-13 (open, your call) Hosting provider and account for M14, and permission to push to GitHub for CI and pull requests.
- Q-14 (open, your call) Which Could items you want (cover upload, password reset email, server-stored reading preferences, and so on) and up to three M15 enhancements.
- Q-15 (open) Are you comfortable explaining Python and Django yourself? I assumed yes when you approved the stack.

**Dependencies:** Python 3.13 (via `py -3.13`) and Node 24 with npm on this machine (installed); a cloud PostgreSQL database and account that **the user** creates (not yet provided); the Docker engine for the ephemeral test database (running since 2026-12-19; image download to be approved in M0); internet access during development, tests against the cloud and the demo; a modern browser; the GitHub repo (pushing needs the user's permission). Later: a hosting account (M14).

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Scope grows because there is no time limit (quality work, Should items, chapters, CI, deployment) | Medium | Medium | Milestone gates, DEC-001 order (Must, then Should, then at most three chosen enhancements), Out-of-scope list |
| Resume/page-save race gives wrong page | Medium | High | Serial saves from the client; server stores the latest request; test AC-030 |
| Authorization gaps (Reader sees admin or other users' data) | Medium | High | Central role check; route-by-route test (AC-006, AC-020) |
| Dashboards disagree with the assessor's definitions | Medium | Medium | Definitions written down here; ask in Q-05; show the definition in the UI |
| Empty charts in the demo | High | Medium | Seed 2 weeks of reading history (FR-038) |
| Scope creep beyond R2 (upload, EPUB, themes, social features) | Medium | Medium | Out-of-scope list; "your call" items need a decision first; DEC-001 |
| AI-generated code has defects | Medium | Medium | Review diffs, run tests, report only executed results (Rulebook section 14) |
| Repo inside OneDrive: `frontend/node_modules` is huge and would sync constantly; file locks | High | Medium | Virtual environment outside OneDrive; `node_modules` junction pointing outside it; verify in M0; otherwise ask before moving the repo (Q-12) |
| Demo breaks on stage | Low | High | Freeze features early (DEC-007); keep a recorded fallback |
| Milestone sizes (S, M, L) are unmeasured, and work is open-ended | Medium | Medium | Gate after each milestone; record real outcomes; re-plan if a milestone surprises us |
| The user is unfamiliar with Python or Django, so cannot defend the code | Medium | High | Q-15; explain each milestone's design and code in plain language; keep Django conventional (no clever tricks) |
| Docker engine was not running (resolved: started 2026-12-19, engine 28.5.1) | Low now | Low | Used only for the ephemeral test database; Docker Desktop must be running when tests run |
| The user has not yet created the cloud database or provided `DATABASE_URL`; M0 and all later milestones are blocked until then | High | High | Ask in every status message; the user adds the value to a git-ignored `.env` themselves |
| Cloud free-tier database sleeps when idle (cold start of several seconds) or hits connection and storage limits | Medium | High (demo) | Warm-up request before the demo; 10 s connection timeout; client retries with backoff; provider limits checked in M0 |
| Network latency to the cloud region slows page turns (NFR-006 target 500 ms) | Medium | Medium | Choose the nearest region; few queries per request; measure once in QA |
| No internet during the demo means no app data | Low | High | Offline fallback: seed an ephemeral local Docker PostgreSQL for the demo only (contradicts NFR-012 if used, so only as a declared fallback) |
| Newer frontend majors than I know (React 19.3.1, Vite 8.4.4, TypeScript 7.1.2, ESLint 10.17.0, Vitest 5.1.2, React Router 8.5.5) cause surprises | Medium | Medium | Pin exact versions; prove them in M0; fall back to the previous major |
| Pulling the PostgreSQL Docker image is a download that needs your approval | Low | Low | Ask in M0 |
| Cookie sessions plus CSRF across a SPA and a Django API are easy to misconfigure | Medium | High | One origin in production, Vite proxy in development, CSRF and authorization-matrix tests (M1), Playwright login test |
| Two languages and two projects (Python and TypeScript) double the tooling | Medium | Low | One command per task in the README; CI runs both; shared OpenAPI contract with generated types (AC-062) |
| CI, deployment and backups need accounts and a push that only the user can approve | Medium | Medium | Ask at M13; M14 waits for the user's go-ahead |

## Feasibility assessment (Phase 2, APPROVED 2026-12-19)
> **SUPERSEDED by Revision R2 (2026-12-19).** This was the Phase 2 feasibility view
> for a 180-minute budget. With no time limit and the Django + DRF + React stack the
> schedule verdict no longer applies; technical and operational verdicts still hold.

| Area | Verdict | Basis |
|---|---|---|
| Technical | **High** | Standard CRUD, session auth and SQL aggregates. Nothing exotic. The hardest parts are: save-progress ordering (AC-030), a role guard on every route, and the dashboard queries. |
| Operational | **High** for a local demo | One machine, no external services, configuration through environment variables, a seed script. Weak spots: cover images by URL need internet (placeholder fallback exists), and the project sits in OneDrive (sync locks on dependency folders and the database file). |
| Schedule | **Tight / at risk** | Plan fits 180 minutes only with thin scope, an unmeasured set of estimates and a 15-minute buffer. A 20% build overrun (about +27 min, estimate) uses the buffer up and then some, so the cut ladder is expected to be needed. |

**Overall:** feasible with strict thin scope and the cut ladder below; not feasible with full polish.

**Environment evidence (checked 2026-12-19, read-only):**
- npm registry reachable (`npm ping`: PONG, 361 ms). Network for installs is not a blocker today.
- Embedded SQL is available with no install: `sqlite3` in Python 3.10.11 (SQLite 3.40.1) and Python 3.13.7 (SQLite 3.50.4); Node 24.11.0 has `node:sqlite` but flags it **experimental** (prints a warning).
- **Docker is installed but its engine is not running** (named-pipe connect failed). A server database through Docker would need Docker Desktop started first. No standalone `psql`/`mysql` exist.
- Ports 3000, 3001, 4000, 5000, 5173, 8000, 8080 are free. 137 GB of disk is free. Chrome and Edge are installed.
- Not verified: Python package index reachability, Docker Desktop start-up time, OneDrive sync behaviour under load.

**Why the plan is smaller than the Phase 1 estimate (195 min to 180 min):** the seed Admin is folded into the auth task, CRUD screens share one pattern, automated tests cover the critical acceptance criteria only (DEC-015), and the UI is minimal. These are planning assumptions, not measurements.

## Task plan (single stream, sequential)
> **SUPERSEDED by Revision R2 (milestones M0 to M15, no clock).** The table below is the
> Phase 2 plan for the old budget and is kept for history only.

No parallel sessions are planned: the slices share the schema and many files, so coordination would cost more than it saves (DEC-014). Times are **estimates**. Each task includes writing its own tests and a smoke run of earlier slices.

| ID | Task | Depends on | Requirements / AC | Completion criteria | Est. min | Cum. min |
|---|---|---|---|---|---:|---:|
| T00 | Phases 0 to 2: inspect, requirements, this plan | none | n/a | Done once Phase 2 is approved. Elapsed time not tracked (Q-06) | n/a | n/a |
| T01 | Phase 3 design and approval: stack, schema/ERD, API list, routes, structure | T00 | DEC-002, DEC-003 | User approved the design; DEC-002/003 filled in | 8 | 8 |
| T02 | Skeleton: structure, DB schema/migration, config and `.env.example`, run script, lint/test scripts, README stub | T01 | NFR-004, 010, 011 | App starts with the documented command; lint and test commands run; `.env` ignored; committed | 12 | 20 |
| T03 | Auth and roles: sign-up, login, logout, hashing, sessions, role guard, seed Admin from config | T02 | FR-001 to 005; AC-001 to 008 | AC-001 to 008 executed; API tests for AC-002/003/004/006/007 pass | 15 | 35 |
| T04 | Books CRUD (Admin) with page entry split by a marker | T03 | FR-006 to 009; AC-009 to 013 | AC-009 to 013 executed; a book survives a restart | 15 | 50 |
| T05 | Catalog, search, category filter, pagination | T04 | FR-024, 025; AC-023 to 025 | AC-023 to 025 executed, including the injection-style inputs | 8 | 58 |
| T06 | Reader core: open, Next/Previous, save page (serial saves), resume, clamp, auto status, auto-add, activity log | T05 | FR-026 to 029; BR-03, 04, 14; AC-026 to 035 | **CP1.** AC-027, 028, 029 (two browser profiles), 030, 032, 034 executed and passing | 18 | 76 |
| T07 | Library CRUD: add, view, update status, remove with cascade | T06 | FR-014 to 017; AC-019 to 022 | AC-019 to 022 executed | 8 | 84 |
| T08 | Reader home: Continue Reading | T07 | FR-030; AC-036 | 45 of 200 shows 22%; Resume works; empty state | 5 | 89 |
| T09 | Reader dashboard: counts, total pages read, progress bars | T07 | FR-031 to 033; AC-042 to 044 | Numbers match hand-computed values on known data | 7 | 96 |
| T10 | Users CRUD (Admin) with safeguards | T03 | FR-010 to 013; AC-014 to 018 | AC-014 to 018 executed; last-Admin and self-delete blocked | 8 | 104 |
| T11 | Bookmarks CRUD | T06 | FR-018 to 021; AC-037 to 039 | AC-037 to 039 executed | 7 | 111 |
| T12 | Ratings: give and change | T07 | FR-022, 023; AC-040, 041 | AC-040, 041 executed; invalid values rejected | 4 | 115 |
| T13 | Admin dashboard: four counts, most-read, charts | T04, T06 | FR-034 to 036; AC-045 to 049 | AC-045 to 049 executed; boundary test at 6 and 8 days passes | 12 | 127 |
| T14 | Demo seed: Admin, 2 to 3 Readers, 6 to 8 short books, 14 days of history | T13 | FR-038; AC-008 | One command resets and fills the database; dashboards and charts show data | 6 | 133 |
| T15 | QA and hardening (Phase 8): AC sweep, route-by-route RBAC check, two-profile resume, secrets scan, 375 px check, fix Critical/High | T14 | AC-001 to 053; NFR-001 to 011 | Every AC marked Passed, Failed or Not tested with evidence; no open Critical/High defect | 20 | 153 |
| T16 | README, demo script, one full rehearsal (Phase 9) | T15 | NFR-011; AC-053 | A fresh-clone dry run of the README works; the 2 to 3 minute demo runs end to end once | 12 | 165 |
| T17 | Buffer for overruns | any | n/a | Unused buffer is not spent on new features | 15 | 180 |

**Totals (estimates):** build T01 to T14 = 133 min; QA 20; documentation and demo 12; buffer 15. Reserved for testing, demo and buffer: 47 min (26%).

**Critical path:** T01, T02, T03, T04, T05, T06, T07, T09 or T13, T14, T15, T16. T10, T11 and T12 are off the critical path and can be reordered or trimmed without blocking the rest.

### Checkpoints and rules
| Checkpoint | Planned minute | Check | If late |
|---|---:|---|---|
| CP1 after T06 | 76 | Headline feature works: log in, read, log out, log in elsewhere, resume | If actual is past 95, apply cut ladder C1 to C3 now |
| CP2 after T12 | 115 | All Reader features work | If actual is past 135, apply C4 and C5 |
| CP3 feature freeze after T14 | 133 | No new features after this (DEC-007) | Freeze at actual minute 150 at the latest |
| CP4 after T15 | 153 | Critical/High defects fixed; ACs reported honestly | Skip all optional polish |

After each task: update this file (status and evidence), run a smoke check of earlier slices, and commit with a meaningful message. Nothing is pushed unless the user asks.

### Cut ladder (agreed order, savings are estimates)
| Step | Cut | Saves (min) | Effect on requirements |
|---|---|---:|---|
| C1 | Show most-read as a table only; keep one chart (pages per day) | 4 | Weakens FR-036 slightly ("charts"); needs the user's awareness |
| C2 | Minimal styling; only guarantee no horizontal scroll and labelled forms | 5 | AC-052 checked at 375 px only |
| C3 | Shorter demo history (7 days) and fewer books | 3 | None |
| C4 | Plain forms for Users CRUD, no list filtering | 3 | None |
| C5 | Non-critical ACs checked manually only | 5 | Less automated coverage |
Total about 20 min. Past C5, **ask the user** before simplifying any Must item.

## MVP
> **SUPERSEDED by Revision R2.** "Thin form", "no Should or Could items" and the T01 to T14 labels no longer apply: all Must and Should items (FR-001 to FR-043) are in scope, built to quality gates.
**Definition:** tasks T01 to T14 deliver every Must requirement (FR-001 to FR-037) in thin form, plus the lean demo seed (FR-038, see DEC-016), then T15 and T16 verify and package it. Basic NFR-008 only: no horizontal scroll, labelled forms, keyboard-usable buttons, progress bars with text values.

**Included:** auth with two roles; Books, Users, Library, Bookmarks and Ratings CRUD; catalog and search; page-by-page reader with saved progress and resume; Continue Reading; Reader dashboard; Admin dashboard with counts, most-read and at least one activity chart; persistent database; lean seed.

## Definition of Done
> Extended by the gate checklist in Revision R2 (full test suite, mypy, ESLint, tsc, diff review). The project-level list below still applies.
**Per task:**
1. Behaviour matches the named FR/AC IDs.
2. Relevant tests or manual checks were actually run, with the real result recorded (Rulebook section 8).
3. Lint and type-check (if configured) were run with no new errors.
4. The app starts and earlier slices still work (smoke check).
5. No secrets in code, logs or Git.
6. This file is updated; AC status changed only with evidence.
7. Committed with a meaningful message (not pushed unless asked).

**Project (release candidate):**
- The README commands work from a fresh clone (AC-053 dry run).
- The critical acceptance criteria **pass** with executed evidence: AC-001, 003, 004, 006, 007, 020, 027, 028, 029, 030, 032, 034, 042, 043, 046, 050, 051.
- Every other AC is marked Passed, Failed or Not tested. A code review alone is never counted as a test.
- No open Critical or High defect; Medium and Low are listed.
- The demo (login, Continue Reading, read, log out, resume from a second browser, Admin dashboard) ran end to end once.
- Known limitations and untested areas are written down.

## Deferred
> **SUPERSEDED by Revision R2.** Most items below are now in scope (see "Scope changes in R2"). Still deferred: the Could items until you choose them, and the out-of-scope list.
- Should: average rating display (FR-039), Admin list search/filter (FR-040), login rate limiting and strength hint, jump-to-page and keyboard arrows (FR-041), responsive and accessibility polish beyond the basics (FR-042).
- Could: cover upload, chapters and table of contents, themes and font size, "read again", streaks, admin preview, file import.
- Testing depth: automated tests for non-critical ACs; load or performance measurement beyond a single local check (NFR-006 is checked once, informally).
- Operations: public hosting, TLS, CI pipeline, backups and restore drills (documented as limitations).
- Out of scope list from Phase 1 is unchanged.

## Revision R2: Django + DRF + React, quality-gated plan (2026-12-19)
**Status:** the user approved the stack ("Approve Django stack") in reply to my combined question about the stack and the quality-gated plan, so I record both as accepted. Items marked "your call" still need a choice from you, and you can veto any item. This supersedes Revision R1 (Next.js, 230 minutes) and the Phase 2 schedule. Revision R1 is kept only in git history and in DECISION_LOG (DEC-002, 003, 020).

**Constraints that stay:** PostgreSQL in the cloud (user creates the account, Neon proposed); no persistent local storage (NFR-012); the Docker engine runs an ephemeral test database only; React frontend with a JSON API.

**No clock (A-14):** the user asked to plan "considering no time limits", so the assignment's 3-hour limit no longer binds. Work is organised in milestones that end in a gate, not in minutes. If a real deadline returns, tell me and I will re-plan. I do not know your Django or Python familiarity; "Approve Django stack" is taken to mean you are comfortable explaining it.

### Scope changes in R2
| Item | Before | Now |
|---|---|---|
| FR-039 average rating and count | Should, deferred | In scope (M9) |
| FR-040 admin search and filter on books and users | Should, deferred | In scope (M2, M7) |
| FR-041 login rate limiting, common-password check, jump-to-page, keyboard arrows | Should, deferred | In scope (M4, M12). The common-password check slightly tightens the accepted password rule (8 to 128 characters) |
| FR-042 responsive, accessible layout | basics only | In scope: WCAG 2.1 AA target, checked with axe and keyboard testing (M12) |
| **FR-043 (new)** chapters: an optional chapter title on a page, a table of contents in the reader, and jump to a chapter or page number | Out (DEC-008) | In scope (M2, M4); partly reverses DEC-008 |
| **NFR-013 (new)** operations: health endpoint, CI on every push, separate dev/staging/production databases, documented backup and restore, runbook | Out | In scope (M14). Needs your accounts and permission to push |
| Hosting the app in the cloud | Deferred | In scope as M14, **your call**: provider and account |
| Cover image upload to cloud object storage, password reset by email, reading themes and font size stored on the server, read again, streaks, admin book preview, file import | Could | **Your call**; each needs a new service or account. Not built unless you choose |
| Enhancements after the gates | none | At most three, chosen by you (M15) |
| Payments, DRM, PDF/EPUB rendering, social login, recommendations, native apps | Out of scope | Unchanged |

The cut ladder (DEC-013) and the time reserves (DEC-014) no longer apply. DEC-001 (MVP-first order) still does: Must items first, then Should, then your enhancements.

### Milestones and gates
Sizes (S, M, L) are relative effort, not measurements. Milestones run in order unless the dependency column allows otherwise.

| ID | Milestone | Depends on | Covers | Exit gate | Size |
|---|---|---|---|---|---|
| M0 | Skeleton and tooling: Django project with split settings, env loader, custom User, cloud DB connection, migrations; Vite React TypeScript app; lint, type-check and test scripts; Docker test-DB script; CI workflow file; README stub | none. **Needs your `DATABASE_URL` and approval to pull the PostgreSQL image** | NFR-004, 010, 011, 012 | Both apps start; one backend test runs against the Docker database; ruff, mypy, ESLint, `tsc`, Vitest pass; `migrate` works on the cloud DB; `node_modules` junction and venv outside OneDrive verified; real outputs recorded | M |
| M1 | Auth, sessions, roles | M0 | FR-001 to 005; AC-001 to 008; NFR-001, 002, 005 | AC-001 to 008 automated and passing, including CSRF and the route-sweep test | M |
| M2 | Books (Admin) with pages and chapters, admin search | M1 | FR-006 to 009, 040, 043; AC-009 to 013, 055, 063 | Passing; structured page editor works; delete cascades verified in the DB | L |
| M3 | Catalog, search, book detail | M2 | FR-024, 025; AC-023 to 025 | Passing, including injection-style inputs | M |
| M4 | Reader core: open, Next/Previous, table of contents, jump, keyboard, resume, auto status, activity | M3 | FR-026 to 029, 041, 043; AC-026 to 035, 055 | Passing; **two-browser-context resume test (AC-029) passes**; AC-030 and AC-031 pass | L |
| M5 | Library | M4 | FR-014 to 017; AC-019 to 022 | Passing | M |
| M6 | Reader home and dashboard | M5 | FR-030 to 033; AC-036, 042 to 044 | Passing on exact fixtures | M |
| M7 | Users (Admin) with safeguards and search | M1 | FR-010 to 013, 040; AC-014 to 018, 063 | Passing; last-Admin rule tested | M |
| M8 | Bookmarks | M4 | FR-018 to 021; AC-037 to 039 | Passing | S |
| M9 | Ratings and average rating | M5 | FR-022, 023, 039; AC-040, 041, 058 | Passing | S |
| M10 | Admin dashboard and SVG charts | M4 | FR-034 to 036; AC-045 to 049 | Passing; 6-day and 8-day boundary test | M |
| M11 | Demo data | M10 | FR-038; AC-008 | One command resets and fills the cloud DB; dashboards show data | S |
| M12 | Hardening and accessibility: rate limiting, CSP and security headers, least-privilege DB role, dependency audits, axe, keyboard, 375 px, measured latency, DB-down behaviour | M2 to M11 | FR-041, 042; NFR-006 to 008; AC-052, 056, 057, 059, 061 | Passing; latency measured and recorded (NFR-006) | M |
| M13 | Full QA and traceability | M12 | all ACs; AC-050, 051, 054, 062 | Every AC marked Passed, Failed or Not tested with evidence; no open Critical or High defect; `docs/TEST_PLAN.md` complete | M |
| M14 | CI, deployment, operations, release | M13 | NFR-013; AC-053, 060 | CI green on push; deployed to a chosen host with separate databases; backup and restore drill done; runbook; fresh-clone README dry run; demo rehearsed. **Needs your accounts and permission to push** | M |
| M15 | Optional enhancements (at most three, your choice) | M14 | none | Each chosen and each rejected alternative logged; gate rerun | n/a |

### Gate checklist (every milestone)
1. Behaviour matches the named FR, NFR and AC IDs.
2. Tests were run and the real output is recorded here; only executed results are reported.
3. `ruff`, `mypy`, ESLint, `tsc` and Prettier are clean for the touched code.
4. Earlier milestones still pass (full suite).
5. No secrets in code, logs or Git.
6. The diff was reviewed (self-review against the Rulebook; a separate review pass if you want one).
7. This file and the decision log are updated; AC status changes only with evidence.
8. Committed with a meaningful message. Nothing is pushed unless you ask. Once pushed, I propose one pull request per milestone.

### Decisions superseded by R2
DEC-002 and DEC-003 (Next.js stack), DEC-013 (cut ladder), DEC-014 (time reserves), DEC-015 (testing depth), DEC-019 (dependencies), DEC-020 (230-minute budget), and DEC-008 in part (chapters). DEC-022's principle (server-side revocable sessions, SameSite plus CSRF protection) stays but is implemented by Django's own session and CSRF middleware. DEC-017 (server-confirmed page turns), DEC-018 (cascades) and DEC-021 (cloud DB, Docker for tests only, no local storage) stand.

## Design (Phase 3, Django + DRF + React, APPROVED 2026-12-19)
This replaces my Next.js design. It was approved by "Approve Django stack".

### 1. Stack selection
**Approved stack:**
- **Backend:** Python 3.13, Django 5.2 LTS, Django REST Framework, `drf-spectacular` (OpenAPI), `psycopg` 3, `argon2-cffi`, Django's own session, CSRF, password and permission machinery.
- **Frontend:** React 19 with TypeScript and Vite, React Router, TanStack Query for server state, `openapi-typescript` to generate API types from the OpenAPI schema, plain CSS modules. No UI framework, no chart library.
- **Database:** PostgreSQL in the cloud (Neon proposed). **Docker:** an ephemeral, volume-less PostgreSQL for automated tests only (DEC-021).
- **Tooling:** `pytest` with `pytest-django`, `ruff`, `mypy` with `django-stubs`, `pip-audit`; Vitest and Testing Library, Playwright with axe, ESLint (with `eqeqeq`), Prettier; GitHub Actions.

**Evidence (read-only, nothing installed, 2026-12-19):** Django 5.2.20 (LTS line) and 6.1.4 are published; `djangorestframework` 3.18.3; `drf-spectacular` 0.30.0; `psycopg` 3.3.10; `pytest-django` 4.14.0; `mypy` 2.5.0; `django-stubs` 6.1.3; React 19.3.1; Vite 8.4.4; TypeScript 7.1.2; ESLint 10.17.0; Vitest 5.1.2; TanStack Query 5.108.9; React Router 8.5.5; Playwright 1.66.1; `openapi-typescript` 7.13.0; Testing Library (React) 16.3.3. **Several frontend majors are newer than my knowledge**, so exact versions are pinned and proven in M0, with a fall back to the previous major if M0 fails.

**Why this stack, with no time limit:** the criteria were re-weighted: security and data integrity 25%, requirement fit 20%, maintainability and testability 20%, explainability 10%, tools on this machine 10%, UI quality 10%, delivery speed 5%. Scores are my subjective judgment.

| Stack | Score |
|---|---:|
| **Django + DRF + React** | **4.5** |
| Spring Boot + React | 4.25 |
| NestJS + React | 4.1 |
| Django server-rendered only | 4.1 |
| Next.js full-stack | 4.05 |
| FastAPI + React | 4.0 |
| Express + React | 3.7 |

The result depends on one judgment: hand-written session, CSRF, validation and migration code scores as riskier than Django's tested equivalents. A TypeScript-strong, Python-weak developer would reasonably pick Next.js; the user chose Django.

**Database specifics for Django on a cloud PostgreSQL:** TLS required (`sslmode=require`); connection settings parsed from `DATABASE_URL` in a few lines (no extra package); if the provider's pooled endpoint is used, `CONN_MAX_AGE=0` and server-side cursors disabled, and migrations use the provider's direct (non-pooled) URL, so a separate `MIGRATION_DATABASE_URL` was dropped in M0 as unnecessary; 10 s connection timeout. The 10 s statement timeout moves to the database role in M12, because poolers such as Neon's reject the startup option. Django's test runner creates a `test_` database, so tests point at the Docker database and refuse to run unless its host is `localhost` or `127.0.0.1` and differs from `DATABASE_URL`.

### 2. Architecture and components
```
Browser: React SPA  --JSON + session cookie + CSRF header-->  Django + DRF  -->  services  -->  ORM  --TLS-->  Cloud PostgreSQL
Production: Django serves the built SPA and the API from one origin.   Development: Vite proxies /api to Django (same origin to the browser).
```
One backend process and one SPA. No microservices, no queue. The Django admin site is **not** installed, so there is one role-checked admin surface (the React admin pages).

| Part | Responsibility |
|---|---|
| `accounts` | Custom User (email login, role), auth endpoints, Admin user CRUD, permission classes, `seed_admin` |
| `catalog` | Book, Page (with optional chapter title); Admin book CRUD; Reader catalog, search, detail, table of contents |
| `reading` | LibraryEntry, Bookmark, Rating, ReadingActivity; progress rules in `services.py`; dashboards in `stats.py`; `seed_demo` |
| `common` | Error handler, pagination, request-id and security-header middleware, JSON logging |
| `frontend/src` | Pages, components, API client and generated types, hooks |

Layers: view or viewset (thin) calls a serializer (validation and shape), then a service function (rules, transactions), then the model. Dependency direction: `reading` depends on `catalog` and `accounts`; `catalog` depends on `accounts`. No repository layer or dependency-injection container (YAGNI).

### 3. Data model (PostgreSQL, Django models)
Tables as in the earlier design, plus chapters:

| Table | Columns and constraints |
|---|---|
| `accounts_user` | id; email (stored lowercase, unique constraint on `Lower(email)`); name (1 to 100); password (Argon2id hash); role (`ADMIN` or `READER`, check); is_active; date_joined |
| `django_session` | Django's session table (revocable server-side sessions) |
| `catalog_book` | id; title (1 to 200); author (1 to 100); category (1 to 50); cover_url (optional http/https, up to 2048); created_at; updated_at |
| `catalog_page` | book (FK, cascade); number (>= 1); text (1 to 5,000); **chapter_title (optional, up to 200)**; unique (book, number) |
| `reading_libraryentry` | user (FK, cascade); book (FK, cascade); status (`PENDING`, `READING`, `COMPLETED`); last_page (>= 1, default 1); furthest_page (>= 0, default 0); added_at; last_read_at; completed_at; unique (user, book) |
| `reading_bookmark` | entry (FK, cascade); page (>= 1); note (up to 255); created_at; unique (entry, page) |
| `reading_rating` | entry (one-to-one, cascade); value (check 1 to 5); updated_at |
| `reading_readingactivity` | user (FK, cascade); book (FK, cascade); page; read_at; indexes on read_at, (user, read_at), book |

- **Chapters (FR-043):** a page with a `chapter_title` starts a chapter; the table of contents is the list of such pages in order. A book without titles has no table of contents.
- **Page count N** is derived with a count. **Cascades implement BR-12**; removing a library entry keeps `ReadingActivity` (DEC-018). Bookmarks store a page number; one beyond a shrunken book opens the last page.
- **Metrics, progress rules and time zone** are exactly as in BR-03 to BR-09 and DEC-009/010; stats functions take `now` as a parameter; day buckets use `Asia/Kolkata` (A-13). The progress transaction locks the entry row with `select_for_update`.
- **Search:** `icontains` (Django escapes `%` and `_`); Postgres handles case-insensitivity beyond plain English letters. Average rating is an aggregate over ratings.
- **Migrations:** Django migrations, committed, checked in CI with `makemigrations --check`.

### 4. API contract (JSON, versionless `/api/`)
OpenAPI is generated by `drf-spectacular`, committed as `docs/openapi.yaml`, and the frontend types are generated from it; CI fails on drift (AC-062). The interactive docs page is enabled in development only.

**Conventions:** JSON bodies; session cookie; `X-CSRFToken` header on unsafe methods (the token comes from `GET /api/auth/csrf/`; login and signup also require it). Lists: `?page=` and `?pageSize=` (default 12, maximum 50) returning `{ items, page, pageSize, total }`. Errors: `{ "error": { "code", "message", "fields" } }` through one exception handler. Status codes: 200, 201, 204, 400 invalid, 401 not signed in, 403 wrong role or missing CSRF, 404 missing or not yours, 409 conflict, 429 throttled, 503 database unreachable, 500 generic.

| Method and path | Who | Purpose |
|---|---|---|
| `GET /api/health/` | public | 200 when the database answers, 503 otherwise |
| `GET /api/auth/csrf/`, `POST /api/auth/signup/`, `POST /api/auth/login/`, `POST /api/auth/logout/`, `GET /api/auth/me/` | public / signed in | Session |
| `GET /api/books/`, `GET /api/books/:id/`, `GET /api/books/:id/toc/`, `GET /api/categories/` | Reader | Catalog, search (`q`, `category`), detail with average rating, chapters |
| `PUT /api/books/:id/rating/` | Reader | Give or change a rating |
| `GET /api/library/`, `POST /api/library/`, `PATCH /api/library/:bookId/`, `DELETE /api/library/:bookId/` | Reader | Library |
| `POST /api/library/:bookId/open/`, `GET /api/read/:bookId/`, `PUT /api/read/:bookId/position/` | Reader | Open, saved page, turn to an absolute page |
| `GET/POST /api/bookmarks/`, `PATCH/DELETE /api/bookmarks/:id/` | Reader | Bookmarks |
| `GET /api/me/home/`, `GET /api/me/dashboard/` | Reader | Continue Reading, dashboard |
| `GET/POST /api/admin/books/`, `GET/PUT/DELETE /api/admin/books/:id/` | Admin | Books, with `pages: [{ chapterTitle?, text }]` and `?q=` search |
| `GET/POST /api/admin/users/`, `GET/PATCH/DELETE /api/admin/users/:id/` | Admin | Users, BR-13 enforced, `?q=` search |
| `GET /api/admin/stats/` | Admin | Totals, most-read, per-day activity |

Reading payload: `{ bookId, title, page: { number, text, chapterTitle }, totalPages, status, percent }`. The page-turn flow is DEC-017: the UI shows a page only after the server confirms it.

### 5. Frontend routes and state
Routes (React Router): `/login`, `/signup`; Reader `/`, `/books`, `/books/:id`, `/read/:bookId`, `/library`, `/dashboard`, `/bookmarks`; Admin `/admin`, `/admin/books`, `/admin/books/new`, `/admin/books/:id/edit`, `/admin/users`, `/admin/users/new`, `/admin/users/:id/edit`.
- **State:** TanStack Query holds server state (caching, retries with backoff, which also rides out a cloud cold start); the current user comes from `/api/auth/me/`. TanStack Query and React Router are added in M1, when first needed; the M0 skeleton uses plain `fetch` and one page. No Redux and **no browser storage** (NFR-012).
- **Reader:** Next/Previous, jump to a page number, chapter table of contents, left/right arrow keys, a live region announcing "Page X of Y", focus moved to the page heading on a turn, reduced-motion respected.
- **Admin book editor:** a structured list of pages (optional chapter title and text each) with a paste-and-split helper (`---PAGE---`) that fills the list on the client.
- **Charts:** SVG bars with a visible data table. **Styling:** CSS modules and design tokens; mobile first; targets at least 44 px.
- **UI states:** loading, empty and error states everywhere; the UI route guard is a convenience, not the security boundary.

### 6. Validation and security boundaries
| Layer | Role |
|---|---|
| HTML attributes | Usability only |
| DRF serializers and model validators | Authoritative validation: the Phase 1 limits table |
| Service guards | Page range, ownership, last-Admin rule |
| Database constraints | Last line: unique, FK, check |

| Concern | Design |
|---|---|
| Authentication | Django auth with the custom email User; Argon2id first in `PASSWORD_HASHERS` (NFR-001); password 8 to 128 characters plus Django's common-password validator; generic login error |
| Sessions | Django database sessions; HttpOnly, SameSite=Lax cookie, Secure in production; key rotated on login; 14-day age; role and deletion are read from the database each request, so changes apply at once (AC-017); `clearsessions` scheduled in operations |
| Authorization | Default permission is `IsAuthenticated`; every view also declares `IsReader` or `IsAdminRole` (or an explicit `AllowAny`); a **route-sweep test** walks the URL resolver and fails on any route without a declared permission |
| Data isolation | Querysets always filter by `request.user`; others' ids return 404 |
| CSRF | Django CSRF middleware; DRF session authentication enforces the token; login and signup require it too |
| Rate limiting | DRF throttles on login and signup (proposed 10 per minute per client), counters in a database cache table so they are shared across workers; 429 on excess (AC-056) |
| XSS and headers | React escapes output; no `dangerouslySetInnerHTML` (grep in QA); a middleware sets a Content-Security-Policy (`default-src 'self'`, `img-src 'self' https:`), `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`; HSTS in production (AC-057) |
| SQL injection | ORM only; `raw()`, `extra()` and cursor use are grepped for in QA and scanned by `bandit` |
| Cover URLs | http/https allow-list; `referrerPolicy="no-referrer"` on the image |
| Secrets | Environment variables or a git-ignored `.env`; `.env.example` has placeholders; settings raise an error if a required secret is missing; no credential has a default in code; CI uses a service container, never cloud credentials |
| Database role | The app connects with a least-privilege role (data changes only); migrations use a separate role (M12, M14) |
| Dependencies | `pip-audit` and `npm audit` in CI |
| Request limits | Django's default body limit (2.5 MB); field and page limits as in the validation table; list page size capped at 50 |
| Known gaps | No email verification or password reset (not requested); no account lockout beyond throttling; no monitoring or alerting service |

### 7. Error handling
One DRF exception handler maps validation, authentication, permission, not-found, conflict and throttle errors to the error shape. Unexpected errors return a generic 500 with a request id and are logged in full server-side only. `OperationalError` (database unreachable) returns 503; the client retries reads with backoff and shows "Cannot reach the database, try again". Multi-row writes use `transaction.atomic`. A React error boundary catches rendering failures. A failed page turn leaves the last confirmed page on screen (AC-031).

### 8. Logging
JSON lines to the console only (no files, NFR-012), with timestamp, level, event and a request id (also returned as `X-Request-ID`). Audit events: login success and failure (user id if known, **no email or password**), Admin create/update/delete of books and users (actor id, action, target id). Never logged: passwords, hashes, session ids, CSRF tokens, request bodies, book text, `DATABASE_URL`. Hosting captures the console stream.

### 9. Test strategy
- **Backend:** `pytest` with `pytest-django` against the Docker database: unit tests for services and stats (exact fixtures, `now` passed in); an API test for every endpoint covering valid, invalid, missing, boundary and failure cases; a **role-by-endpoint authorization matrix** and ownership (IDOR) tests; CSRF-missing tests; throttle tests; constraint tests at the database level; `makemigrations --check`; coverage reported as a signal, not a gate.
- **Frontend:** Vitest with Testing Library for components and forms (progress math, disabled states, chart table); generated API types must match the committed OpenAPI schema.
- **End to end:** Playwright against the real stack on the Docker database: sign-up to login to read to logout to **resume in a second browser context** (AC-029), admin CRUD, dashboards, 375 px and 1280 px viewports, a simulated failed save (AC-031), axe accessibility scans, a no-CSP-violation check.
- **Static and security:** ruff, mypy, ESLint (`eqeqeq`), `tsc`, Prettier, `bandit`, `pip-audit`, `npm audit`, `manage.py check --deploy`, repo greps for secrets, `dangerouslySetInnerHTML`, raw SQL, `localStorage`.
- **Non-functional:** page-turn latency against the cloud database measured over about 30 requests (NFR-006); cold-start and database-down behaviour exercised.
- **Traceability:** `docs/TEST_PLAN.md` maps every AC to a test or a manual step from M0 on. Only executed tests are reported; each AC ends as Passed, Failed or Not tested.
- **CI:** GitHub Actions runs the backend (PostgreSQL service container), frontend and end-to-end jobs on every push. It runs once the repository is pushed, which needs your permission.

### 10. Project structure
```
<repo root>                       (today the "Delhi police" folder)
  backend/    manage.py  pyproject.toml  requirements.txt  requirements-dev.txt
    config/   settings/{base,dev,prod,test}.py  urls.py  wsgi.py  env.py
    accounts/ catalog/ reading/ common/     (models, serializers, views, services, tests)
  frontend/   package.json  vite.config.ts  tsconfig.json  eslint.config.js
    src/      api/ components/ pages/ hooks/ styles/ routes.tsx main.tsx
    tests/    e2e/
  scripts/    with-test-db.ps1  link-node-modules.ps1
  docs/       TEST_PLAN.md  openapi.yaml  ARCHITECTURE.md  RUNBOOK.md
  .github/workflows/ci.yml   .env.example   .gitignore   README.md
  ai_agent_assessment_kit/   existing kit and project documents (kept as is)
```
- **OneDrive (verified in M0):** the Python virtual environment is `$HOME\.venvs\reading-portal`. npm cannot install into a junction (it removes it), so `npm install` runs first and `scripts/link-node-modules.ps1` then moves `node_modules` to `$HOME\.node-modules\reading-portal-frontend\node_modules` and links it back; the real folder must itself be named `node_modules` or Node cannot resolve dependencies. The script is re-run after every install. (A folder this app creates directly under `%LOCALAPPDATA%` would be private to the app, so that location was not used.)
- **Configuration variables:** `DJANGO_SETTINGS_MODULE`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` (production), `DATABASE_URL`, `TEST_DATABASE_URL` (set by `with-test-db.ps1`), `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `DEMO_USER_PASSWORD`, `LOG_LEVEL`. No credential has a default in code.
- **Seeding:** `seed_admin` is idempotent; `seed_demo --reset` refills realistic demo data (public-domain or self-written books with chapters, Readers, 14 days of activity) in the cloud database.

### 11. Choices that are still yours
1. **The cloud account and `DATABASE_URL`** (Neon proposed). Blocks M0.
2. **Approval to pull the PostgreSQL Docker image** (a download), at M0.
3. **Permission to push to GitHub** (needed for CI and pull requests) and a **hosting provider and account** for M14.
4. **Which Could items**, if any, you want (cover upload, password reset email, server-stored reading preferences, and so on) and up to three M15 enhancements.
5. Defaults I am applying unless you object: chapters in scope, the common-password check, throttle of 10 per minute, Neon as the provider, the `Asia/Kolkata` day buckets, sign-up redirecting to login.

## Approved technical decisions
**APPROVED by the user on 2026-12-19 ("Approve Django stack").** Exact versions are pinned and proven in M0; if M0 fails, the previous major is used and the change is logged.
- Language/runtime: Python 3.13 (via `py -3.13`; the default `python` here is 3.10.11) for the backend; TypeScript on Node 24 for the frontend
- Frontend: React 19, Vite, React Router, TanStack Query, plain CSS modules, SVG charts
- Backend: Django 5.2 LTS with Django REST Framework, OpenAPI by `drf-spectacular`, Django sessions and CSRF
- Database: PostgreSQL in the cloud (Neon proposed); ephemeral Docker PostgreSQL for tests only
- Libraries: `psycopg`, `argon2-cffi`, `djangorestframework`, `drf-spectacular`; frontend `react-router`, `@tanstack/react-query`; dev tooling in section 1
- Architecture: modular Django monolith plus a React SPA, one origin in production
- Deployment target: local for development; cloud hosting in M14, your call
- **Versions pinned and proven in M0 (2026-12-19):** Django 5.2.20, DRF 3.18.3, drf-spectacular 0.30.0, psycopg 3.3.10, argon2-cffi 25.1.0; pytest 9.2.0, pytest-django 4.14.0, ruff 0.17.8, mypy 2.5.0, django-stubs 6.1.3, djangorestframework-stubs 3.18.2; React 19.3.1, Vite 8.4.4, @vitejs/plugin-react 6.3.1, **TypeScript 5.9.3** (not 7.1.2: `openapi-typescript` 7.13.0 needs 5.x and typescript-eslint 8.76.0 needs below 6.1), ESLint 10.17.0, typescript-eslint 8.76.0, Prettier 3.10.3, Vitest 5.1.2, **jsdom 29.1.1** (not 31.3.0: that needs Node 24.15 or newer, and this machine has 24.11.0), Testing Library, @types/node 24.19.5. Test database image: `postgres:17-alpine`. React Router, TanStack Query, `pip-audit`, `bandit` and Playwright are not installed yet; each arrives with the milestone that needs it (DEC-028).
See DECISION_LOG.md for rationale and opportunity costs (DEC-023 to DEC-027, plus DEC-017, 018, 021).

## Commands
**Verified in M0 (2026-12-19).** The full, runnable list is in `README.md`; these are the same commands.
- Python environment (outside OneDrive): `py -3.13 -m venv "$HOME\.venvs\reading-portal"`, then call tools by full path (`$venv = "$HOME\.venvs\reading-portal\Scripts"`)
- Install: `& "$venv\python.exe" -m pip install -r backend\requirements-dev.txt`; `npm --prefix frontend install`, then `.\scripts\link-node-modules.ps1`
- Configure: copy `.env.example` to `.env` and fill in `DJANGO_SECRET_KEY` and `DATABASE_URL` yourself
- Migrate: `python manage.py migrate` in `backend` (verified on a throwaway database only; **not** yet on the cloud database)
- Development: `python manage.py runserver` in `backend`, and `npm --prefix frontend run dev`, then open http://localhost:5173
- Backend tests: `docker pull postgres:17-alpine` once, then in `backend`: `..\scripts\with-test-db.ps1 { & "$venv\pytest.exe" }`
- Frontend tests: `npm --prefix frontend test` (Playwright end-to-end tests arrive with M1)
- Lint/format: `ruff check .` and `ruff format --check .` in `backend`; `npm --prefix frontend run lint` and `run format:check`
- Type-check: `mypy .` in `backend`; `npm --prefix frontend run typecheck`
- API schema: `manage.py spectacular --settings=config.settings.test --validate --fail-on-warn --file ..\docs\openapi.yaml`, then `npm --prefix frontend run gen:api`
- Build and deploy checks: `npm --prefix frontend run build`; `manage.py check --deploy --settings=config.settings.prod` (two known warnings, see Known limitations)

## Current status
- Completed: Phases 0 to 9. All Must-have requirements (FR-001 to FR-037) and the Should items FR-038 to FR-042 are built; FR-043 (chapters and table of contents) is built too.
- Blocked on the user: the cloud PostgreSQL database (`DATABASE_URL` in `.env` is empty). Nothing has run against it.
- Known defects: see `docs/ASSESSMENT.md` (QA section).

## Verification evidence
| Check | Command/method | Actual result | Date |
|---|---|---|---|
| Backend install | `pip install -r backend\requirements-dev.txt` in a Python 3.13.7 venv | Installed; Django 5.2.20, DRF 3.18.3 and the other pins as listed | 2026-12-19 |
| Backend tests | `scripts\with-test-db.ps1 { pytest }` (PostgreSQL 17 container) | **42 passed**, 0 failed (8 of them need a database; run alone with no database they fail as designed, 34 pass) | 2026-12-19 |
| Backend lint | `ruff check .`, `ruff format --check .` | All checks passed; 26 files formatted | 2026-12-19 |
| Backend types | `mypy .` (strict, django-stubs, DRF stubs) | No issues in 26 source files | 2026-12-19 |
| Migrations | `makemigrations --check --dry-run` on the container | No changes detected; `0001_initial` applies cleanly (`migrate` on the container) | 2026-12-19 |
| API contract | `spectacular --validate --fail-on-warn`; `npm run gen:api` | Valid, no warnings; `docs/openapi.yaml` and `schema.d.ts` regenerated unchanged | 2026-12-19 |
| Frontend lint | `npm run lint`, `npm run format:check` | Both exit 0 | 2026-12-19 |
| Frontend types | `npm run typecheck` (tsc, app and config) | Exit 0 | 2026-12-19 |
| Frontend tests | `npm test` (Vitest 5.1.2, jsdom) | **5 passed**, 0 failed | 2026-12-19 |
| Build | `npm run build` | Built; 17 modules, JS 219.59 kB (68.70 kB gzip) | 2026-12-19 |
| Linters can fail | Deliberately bad probe files (removed afterwards) | ESLint `eqeqeq` error, `tsc` type error, ruff and mypy errors all reported | 2026-12-19 |
| Startup (throwaway DB) | `manage.py migrate`, `runserver :8000` + `npm run dev :5173` | `/api/health/` 200 `{"status":"ok"}` direct and through the Vite proxy; page HTML served; ports closed afterwards | 2026-12-19 |
| Database down | Real HTTP request, database URL pointing at a closed port | 503 `{"status":"unavailable"}` in about 2 s, no internal detail in the body | 2026-12-19 |
| Deploy check | `check --deploy --settings=config.settings.prod` (throwaway env values) | 2 warnings: `SECURE_HSTS_SECONDS`, `SECURE_SSL_REDIRECT` (planned for M12 and M14) | 2026-12-19 |
| Dependency audit | `npm audit` | 0 vulnerabilities. `pip-audit` not installed yet (M12) | 2026-12-19 |
| Secrets and risky APIs | Pattern scan of files git would add; grep for `dangerouslySetInnerHTML`, web storage, raw SQL, `eval` | One match: a placeholder format comment in `.env.example`; no others | 2026-12-19 |
| README commands | Every command in README.md re-run as written | All exit 0 | 2026-12-19 |
| M1 backend tests | `with-test-db.ps1 { pytest }` | **98 passed**, 0 failed (auth API, roles, CSRF, sessions, seed, error shape, route sweep) | 2026-12-19 |
| M1 backend lint/types | `ruff check`, `ruff format --check`, `mypy .` | Clean; 43 source files | 2026-12-19 |
| M1 frontend | `npm run lint`, `format:check`, `typecheck`, `test`, `build` | All exit 0; **25 tests passed** (3 files) | 2026-12-19 |
| M1 live workflow | Script over HTTP through the Vite proxy (throwaway DB) | signup 201 (role forced to READER); duplicate email in other case 400; wrong password and unknown email identical 400; login 200 with HttpOnly session cookie; me 200; logout 204; me 401 afterwards; seeded Admin logs in; logout without the CSRF header 403 and the session survives | 2026-12-19 |
| Full backend | `with-test-db.ps1 { pytest }` | **306 passed**; ruff, ruff format and mypy clean | 2026-12-19 |
| Full frontend | lint, format, tsc, vitest, build | all exit 0; **36 tests passed**; `npm audit` 0 vulnerabilities | 2026-12-19 |
| Live workflow (Phase 6) | script through the Vite proxy with a Django restart | **17 of 17 checks passed** | 2026-12-19 |
| Browser pane | logged in as a demo Reader, listed, opened and turned pages | worked; seen on screen | 2026-12-19 |
| **Cloud database** | `manage.py migrate` against `DATABASE_URL` | **NOT RUN**: `.env` does not exist | |
| **CI workflow** | GitHub Actions | **NOT RUN**: nothing pushed | |
| **Fresh clone** | README on another machine | **NOT RUN** | |

Documentation-only checks so far: tools found (Node 24.11.0, npm 11.6.1, Python 3.10.11 and 3.13.7, Java 17, Rust 1.90, Docker 28.5.1, Git 2.51.0); remote repo had no branches (2026-12-19). Phase 3 revision checks (2026-12-19, nothing installed): `Start-Process` Docker Desktop, then `docker info` returned server version 28.5.1 after about 48 s (images 0; 13 older local volumes, about 1.08 GB, not mine, untouched); `npm view` shows Next 16.5.3, React 19.3.1, Express 5.3.0, Vite 8.4.4, `pg` 8.23.1, `zod` 4.6.7, `@node-rs/argon2` 2.2.2, `argon2` 0.45.3, `bcryptjs` 3.0.3, Vitest 5.1.2, TypeScript 7.1.2, ESLint 10.17.0, Prettier 3.10.3 (Next requires Node >= 20.9.0; installed Node is 24.11.0); outbound TCP 5432 and 443 to a public test host both reachable (`Test-NetConnection`, no data sent). Earlier Django-era check (superseded): Django 5.2.20 and 6.1.4, argon2-cffi 25.1.0. Phase 2 environment checks (2026-12-19): `npm ping` PONG 361 ms; Docker engine not running; dev ports free; 137 GB free; `sqlite3` present in both Pythons; `node:sqlite` present but experimental. Django-stack package check (2026-12-19, read-only, nothing installed): `djangorestframework` 3.18.3, `drf-spectacular` 0.30.0, `psycopg` 3.3.10, `pytest-django` 4.14.0, `mypy` 2.5.0, `django-stubs` 6.1.3, `fastapi` 0.168.3, `sqlalchemy` 2.1.10, `@tanstack/react-query` 5.108.9, `react-router` 8.5.5, `@playwright/test` 1.66.1, `openapi-typescript` 7.13.0, `@testing-library/react` 16.3.3, `@nestjs/core` 12.7.3; Maven and Gradle are not installed.

## Known limitations and risks
- **M0 deviations from the plan (details in DEC-028):** TypeScript 5.9.3 and jsdom 29.1.1 instead of the newest majors; the Python environment is `$HOME\.venvs\reading-portal` instead of `%LOCALAPPDATA%`; `node_modules` is moved and linked by a script after each install; TanStack Query, React Router, Playwright, `pip-audit` and `bandit` are deferred to the milestones that need them; `MIGRATION_DATABASE_URL` was dropped; the statement timeout moves to M12.
- `manage.py check --deploy` reports `SECURE_HSTS_SECONDS` and `SECURE_SSL_REDIRECT`: deliberately deferred to M12 and M14, because the right values depend on the chosen host.
- The Docker volume count read 13 in an earlier note and 10 on 2026-12-19. All 10 predate today and none came from this project; I do not know why the count differs and my commands do not create or remove volumes.
- Vitest and Playwright are not yet used for accessibility or keyboard checks; the single page has `main`, a heading and a `role="status"` message only.
- Requirements are accepted but rest on assumptions A-01 to A-14 (accepted as defaults, not independently validated against the assessor's expectations). Revision R2 added FR-043, NFR-013 and AC-055 to AC-063 by my proposal, accepted with the stack approval.
- The plan has no time estimates, only relative milestone sizes; the real effort is unknown until M0 and M1 are done.
- Design limitations: the app depends on internet access and on a cloud free tier (cold starts, connection limits); no email verification or password reset (not requested); no account lockout beyond throttling; no monitoring or alerting service; categories are case-sensitive free text; a Completed book moved back shows its current page with a Completed badge; the Django development server is not a production server (M14 chooses a production server).
- The "kit" files live in `ai_agent_assessment_kit/code/`, not `./code/` as the prompts say. This file is edited in place there.
- The Git author email was set for this repo only; the global config still has a placeholder.

## Demo plan (draft)
- Startup: one documented command sequence from the README (to be written).
- Demo data: 1 Admin, 2 to 3 Readers, 6 to 8 short public-domain or self-written books, 2 weeks of seeded reading history.
- Primary user journey: Reader logs in, sees Continue Reading, reads a few pages, logs out, logs in from a second browser, and resumes on the same page.
- Differentiating feature: server-side resume across devices, backed by the Admin dashboard's activity charts.
- Fallback: a short recorded run-through; if the internet or the cloud database is down, a declared offline fallback using an ephemeral local Docker PostgreSQL seeded for the demo only.

## Update rules
- Update after each accepted phase or meaningful implementation slice.
- Never mark a requirement/test complete without evidence.
- Never record credentials, API keys, passwords or private secrets.
