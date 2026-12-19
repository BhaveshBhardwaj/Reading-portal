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
> Phase 3 (design) is **APPROVED** by the user on 2026-12-19 ("Approve, option A").
> The user had rejected my first (Django, SQLite) design and asked for PostgreSQL
> in the cloud, no local storage, the Docker engine running, and Express or
> Next.js with React and a JSON API. The approved design is "Design (Phase 3,
> REVISED)", including the eight items in its section 11. **Schedule option A
> was chosen: the budget is extended to about 230 minutes** (Revision R1, DEC-020).
> Next: Phase 4 (project skeleton), which is blocked until the user provides a
> cloud PostgreSQL `DATABASE_URL`.
> Items tagged `[A-xx]` are accepted assumptions; `[Q-xx]` questions are
> resolved in "Assumptions and open questions" below.

## Overview
- Project name: Online Reading Portal (Kindle-style). GitHub repo: `BhaveshBhardwaj/Reading-portal` (was empty when linked).
- Problem statement: Simple reading sites forget where the reader stopped, so the reader has to find the page again each time. Build a web portal where users read books online page by page, with progress remembered on the server.
- Target users: **Reader** (browses, reads, tracks own progress) and **Admin** (manages books and users, watches portal usage).
- Main user outcome: A Reader opens a book and lands on the page they left, even after logout or on another device.
- Time budget: the assignment says 3 hours; on 2026-12-19 the user approved extending it to about 230 minutes (schedule option A, DEC-020) because of the chosen stack. AI tools are allowed.

### Users and goals
| User | Goals |
|---|---|
| Reader | Find a book; read it page by page; resume exactly where they stopped on any device; see what they are reading and how far along they are; keep bookmarks and ratings |
| Admin | Keep the catalog and user accounts correct; see how much the portal is used and which books are popular |

## Requirements (ACCEPTED 2026-12-19; checkboxes mean "implemented and verified", all still open)

### Must (every numbered item in the assignment is nominally Must; see slice order in "MVP")
**Auth and roles**
- [ ] FR-001: Public sign-up (name, email, password) creates a **Reader**. [A-01]
- [ ] FR-002: Login with email + password; failure message does not reveal whether the email exists.
- [ ] FR-003: Logout ends the session.
- [ ] FR-004: Two roles, Admin and Reader. Every protected action is authorized on the server. Admins cannot use reader features and Readers cannot use admin features. [A-04]
- [ ] FR-005: The first Admin is created by seed/config, never by public sign-up. [A-01]

**Books (Admin)**
- [ ] FR-006: Create a book: title, author, category, cover image, content as ordered pages (at least 1). [A-02, A-03]
- [ ] FR-007: View books (admin list and detail).
- [ ] FR-008: Update book fields and its pages.
- [ ] FR-009: Delete a book, with confirmation. Dependent data is removed (see BR-12).

**Users (Admin)**
- [ ] FR-010: Create a user (name, email, password, role).
- [ ] FR-011: View users (list and detail). Passwords and hashes are never shown.
- [ ] FR-012: Update a user (name, email, role, optional new password).
- [ ] FR-013: Delete a user, with confirmation. Their data is removed. An Admin cannot delete themself or remove the last Admin (BR-13).

**My Library (Reader)**
- [ ] FR-014: Add a book to the library (no duplicates).
- [ ] FR-015: View own library with status and progress.
- [ ] FR-016: Update a book's status (Pending / Reading / Completed).
- [ ] FR-017: Remove a book from the library, with confirmation (BR-12).

**Bookmarks and ratings (Reader)**
- [ ] FR-018: Create a bookmark on a page of a book (optional note). [A-08]
- [ ] FR-019: View own bookmarks (per book and across books).
- [ ] FR-020: Update a bookmark (its note). [A-08]
- [ ] FR-021: Delete a bookmark.
- [ ] FR-022: Give a 1 to 5 rating to a book.
- [ ] FR-023: Change that rating. (No rating delete: not requested.)

**Browse, search, read**
- [ ] FR-024: Browse the catalog (paginated list with cover, title, author, category).
- [ ] FR-025: Search by title or author; filter by category.
- [ ] FR-026: Open a book and read one page at a time with Next and Previous.
- [ ] FR-027: Save the current page on the server on every page change.
- [ ] FR-028: Reopening a book resumes at the saved page, across logout, sessions and devices.
- [ ] FR-029: Status updates automatically: first open moves Pending to Reading; reaching the last page moves to Completed (BR-03). [A-05]
- [ ] FR-030: Reader home shows "Continue Reading": each Reading book with "page X of Y", percent complete, and a Resume action.

**Dashboards**
- [ ] FR-031: Reader dashboard shows counts of Completed, In progress, Pending books.
- [ ] FR-032: Reader dashboard shows total pages read (BR-06).
- [ ] FR-033: Reader dashboard shows a progress bar per book.
- [ ] FR-034: Admin dashboard shows total users, active users (read in last 7 days), total books, books currently being read.
- [ ] FR-035: Admin dashboard shows most-read books (BR-08).
- [ ] FR-036: Admin dashboard shows simple charts of reading activity (at least pages read per day for 7 days, and most-read books).

**Persistence**
- [ ] FR-037: All data lives in a backend database and survives restarts.

### Should
- [ ] FR-038: Seed/demo data: 1 Admin, 2 to 3 Readers, 6 to 8 books with page content, and 2 weeks of reading history so charts are not empty.
- [ ] FR-039: Show each book's average rating and rating count.
- [ ] FR-040: Admin search/filter on the books and users lists.
- [ ] FR-041: Login rate limiting; password strength hint; "page X of Y" jump or keyboard arrows in the reader.
- [ ] FR-042: Responsive, accessible layout (see NFR-008).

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
| AC-001 | FR-001 | Valid sign-up creates a Reader who can then log in | API test + manual | Not tested |
| AC-002 | FR-001 | Duplicate email (any case), bad email format or password under 8 characters is rejected with a field message and creates nothing | API test | Not tested |
| AC-003 | BR-01 | Sign-up cannot create an Admin (role in the request is ignored or rejected) | API test | Not tested |
| AC-004 | FR-002 | Valid login starts a session; wrong password and unknown email return the same error | API test | Not tested |
| AC-005 | FR-003 | After logout, protected pages and API calls return 401 or redirect to login, including via browser Back | API test + manual | Not tested |
| AC-006 | FR-004 | Every protected endpoint returns 401 without a session; every admin endpoint returns 403 to a Reader | API test (route-by-route) | Not tested |
| AC-007 | FR-004 | Reader-only endpoints (library, bookmarks, ratings, progress) return 403 to an Admin | API test | Not tested |
| AC-008 | FR-005 | On a fresh database, the seed produces one Admin who can log in; credentials come from configuration documented in the README | Manual + DB check | Not tested |
| AC-009 | FR-006,007 | Admin creates a book with all fields and 3 or more pages; it appears in the admin list and the catalog and survives a restart | Manual + API test | Not tested |
| AC-010 | FR-006 | Missing title/author/category, zero pages, over-limit text or a malformed cover URL is rejected | API test | Not tested |
| AC-011 | FR-008 | Admin edits fields and page text; a Reader sees the change on the next load | Manual | Not tested |
| AC-012 | FR-009, BR-12 | Admin deletes a book after confirmation; the book and its pages, entries, bookmarks, ratings and activity are gone; no orphan rows | Manual + DB check | Not tested |
| AC-013 | FR-006 to 009 | A Reader cannot create, update or delete a book | API test | Not tested |
| AC-014 | FR-010 | Admin creates a user with a chosen role; that user can log in | Manual + API test | Not tested |
| AC-015 | FR-011 | User list, detail and API responses never contain a password or hash | API test + manual | Not tested |
| AC-016 | FR-012 | Admin updates name, email, role and password; a duplicate email is rejected; the new password works and the old one does not | API test | Not tested |
| AC-017 | FR-013, BR-12 | Admin deletes a Reader after confirmation; their data is gone, they cannot log in, and their open session no longer works | Manual + API test | Not tested |
| AC-018 | BR-13 | Admin cannot delete themself or delete/demote the last Admin | API test | Not tested |
| AC-019 | FR-014, BR-02 | Adding a book creates an entry with status Pending and 0% progress; adding it again does not create a duplicate | API test | Not tested |
| AC-020 | FR-015, NFR-002 | The library lists only the caller's entries; another user's entry id returns 403 or 404 | API test | Not tested |
| AC-021 | FR-016 | Status can be changed to Pending, Reading or Completed and persists; any other value is rejected | API test | Not tested |
| AC-022 | FR-017, BR-12 | Removing a book deletes only that Reader's entry, progress, bookmarks and rating for it; other Readers are unaffected | Manual + DB check | Not tested |
| AC-023 | FR-024 | The catalog shows cover, title, author, category; it is paginated with a capped page size | Manual + API test | Not tested |
| AC-024 | FR-025 | Search matches title or author case-insensitively; the category filter works alone and combined; no results shows an empty state | Manual + API test | Not tested |
| AC-025 | NFR-003 | Search text such as `' OR 1=1 --`, `%` and `<script>` is treated as literal text with no error | API test | Not tested |
| AC-026 | FR-026 | A new Reader opening a book sees "Page 1 of N"; Next goes to 2; Previous returns to 1 | Manual + UI test | Not tested |
| AC-027 | FR-026 | Previous is disabled on page 1 and Next on the last page; the API rejects out-of-range pages | Manual + API test | Not tested |
| AC-028 | FR-027 | Each page change is stored on the server (visible through the API or DB) without relying on browser storage | API test + DB check | Not tested |
| AC-029 | FR-028 | After logout and login, and in a second browser profile with the same account, the book reopens on the last page | Manual (2 profiles) | Not tested |
| AC-030 | FR-027 | After 10 rapid Next clicks, reloading shows the page that was displayed last | Manual / UI test | Not tested |
| AC-031 | NFR-007 | If the save call fails (server stopped), the UI shows an error and does not claim the page was saved | Manual | Not tested |
| AC-032 | BR-03, FR-029 | First open moves Pending to Reading; reaching the last page sets Completed and 100%; going back does not revert it | API test + manual | Not tested |
| AC-033 | BR-14 | Opening a book not in the library adds it with status Reading | API test | Not tested |
| AC-034 | BR-04 | After an Admin cuts a book below a Reader's saved page, the Reader resumes at the last available page with no error | API test | Not tested |
| AC-035 | NFR-003 | HTML typed into book text, title, author or note is displayed as text and never executed; an unknown book id shows a not-found page | Manual + API test | Not tested |
| AC-036 | FR-030, BR-05 | Home lists only Reading books with "page X of Y", floor percent (45 of 200 shows 22%), and a Resume button that opens that page; there is an empty state | Manual + API test | Not tested |
| AC-037 | FR-018,019 | A Reader bookmarks a page (with or without a note); it appears in the list and opens that page | Manual + API test | Not tested |
| AC-038 | BR-11 | A duplicate bookmark or an out-of-range page is rejected | API test | Not tested |
| AC-039 | FR-020,021 | A Reader can update a note and delete a bookmark; another user's bookmark id returns 403 or 404 | API test | Not tested |
| AC-040 | FR-022,023, BR-10 | A rating of 1 to 5 is saved; changing it replaces the old one; 0, 6, 3.5 and text are rejected | API test | Not tested |
| AC-041 | FR-022 | A rating persists after logout and login | Manual | Not tested |
| AC-042 | FR-031 | Completed, In progress and Pending counts match the library statuses for known seed data and sum to the library size | API test | Not tested |
| AC-043 | FR-032, BR-06 | Total pages read matches a hand-computed value for known seed data; a new Reader shows 0 | API test | Not tested |
| AC-044 | FR-033, NFR-008 | Each library book has a progress bar whose value equals its percent and which also shows "page X of Y" as text | Manual | Not tested |
| AC-045 | FR-034 | Total users and total books match direct DB counts; the dashboard is Admin-only | API test + DB check | Not tested |
| AC-046 | FR-034, BR-07 | Active users counts a user with a page turn 6 days ago but not one at 8 days ago (boundary test with seeded events) | API test | Not tested |
| AC-047 | FR-034, BR-09 | Books currently being read equals the number of distinct books with a Reading entry | API test | Not tested |
| AC-048 | FR-035, BR-08 | Most-read list is ordered per BR-08, has a fixed top N, and ties are deterministic | API test | Not tested |
| AC-049 | FR-036 | A pages-per-day chart for 7 days renders correct values for seed data and shows an empty state with no data; a most-read chart renders | Manual + API test | Not tested |
| AC-050 | FR-037 | After a server restart, users, books, library, progress, bookmarks and ratings are all still present | Manual | Not tested |
| AC-051 | NFR-001, NFR-004 | The DB holds only password hashes; `.env` is not tracked by Git; a scan of the repo finds no secrets | DB check + `git ls-files` + grep | Not tested |
| AC-052 | NFR-008 | Reading, library and dashboard are usable at 375 px and 1280 px wide without horizontal scroll | Manual | Not tested |
| AC-053 | NFR-011 | From a fresh clone, the README commands install, start, test and build the app | Manual dry run | Not tested |
| AC-054 | NFR-012 | No database file, Docker volume or log file is created by running the app; the source has no `localStorage`, `sessionStorage` or file-write calls for application data; data written before a restart is still in the cloud database afterwards | Repo grep + file listing before and after a run + restart check | Not tested |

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

**Questions and resolutions** (the user answered "Approve defaults", so each default below is the accepted answer):
- Q-01 Login identifier: **email** (RESOLVED, default).
- Q-02 Reading a book auto-adds it to the library (BR-14) (RESOLVED, default).
- Q-03 Admin enters book content as pasted text split into pages by a marker; no file import in the MVP (RESOLVED, default).
- Q-04 Admins do not read books; no preview in the MVP (RESOLVED, default).
- Q-05 "Active user" and "most-read" use the BR-07 and BR-08 definitions (RESOLVED, default).
- Q-06 The 3-hour budget includes planning and design phases, as the estimate assumes (RESOLVED, default). The user has not told me when the clock started, so remaining time is not tracked here.
- Q-07 Stack and database preference: **answered by the user in Phase 3** (2026-12-19): no Django; Express or Next.js with React and a JSON API; PostgreSQL in the cloud; no local storage; run the Docker engine. I proposed Next.js (design section 1).
- Q-08 Cloud provider: **Neon approved as the proposal** (2026-12-19). **Still open and blocking:** the user has not yet created the account or given me a way to use it; the user must put `DATABASE_URL` in a git-ignored `.env` themselves. I will not create the account or handle the credential.
- Q-09 Docker's role: **RESOLVED** (approved 2026-12-19): an ephemeral, volume-less PostgreSQL for automated tests only. Image download to be confirmed at T02.
- Q-10 Meaning of "no local storage" (NFR-012): **RESOLVED** (approved 2026-12-19) as proposed in design section 1.
- Q-11 Schedule: **RESOLVED**: option A, budget about 230 minutes (Revision R1, DEC-020).
- Q-12 OneDrive: **RESOLVED with the proposed default** (approved 2026-12-19): junctions for `node_modules` and `.next` pointing outside OneDrive, verified in T02; if junctions fail, I will ask before moving the repo.

**Dependencies:** Node 24 and npm on this machine (installed); a cloud PostgreSQL database and account that **the user** creates (not yet provided); the Docker engine for the ephemeral test database (running since 2026-12-19, image download to be approved at T02); internet access during development and the demo; a modern browser; the GitHub repo for hosting code.

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Budget too tight for all 9 areas | High | High | Thin vertical slices; shared CRUD patterns; a stated cut line (DEC-013); budget extended to about 230 min (option A, DEC-020) |
| Resume/page-save race gives wrong page | Medium | High | Serial saves from the client; server stores the latest request; test AC-030 |
| Authorization gaps (Reader sees admin or other users' data) | Medium | High | Central role check; route-by-route test (AC-006, AC-020) |
| Dashboards disagree with the assessor's definitions | Medium | Medium | Definitions written down here; ask in Q-05; show the definition in the UI |
| Empty charts in the demo | High | Medium | Seed 2 weeks of reading history (FR-038) |
| Scope creep (upload, EPUB, chapters, themes) | Medium | Medium | Out-of-scope list and DEC-001 |
| AI-generated code has defects | Medium | Medium | Review diffs, run tests, report only executed results (Rulebook section 14) |
| Repo inside OneDrive: `node_modules` and `.next` are huge and would sync constantly; file locks | High | Medium | Junctions pointing outside OneDrive, or move the repo (Q-12); verify in T02 |
| Demo breaks on stage | Low | High | Freeze features early (DEC-007); keep a recorded fallback |
| Estimates are unmeasured; a 20% build overrun exceeds the 15-minute buffer | High | High | Checkpoints CP1 to CP4 and the cut ladder C1 to C5 (Phase 2 plan, DEC-014) |
| Elapsed time for Phases 0 to 2 is unknown (not given at approval), so the real remaining budget is unknown | Medium | Medium | Plan is sized against the full 180 min; if the user later reports a large elapsed time, re-plan the buffer and apply the cut ladder early |
| Docker engine was not running (resolved: started 2026-12-19, engine 28.5.1) | Low now | Low | Used only for the ephemeral test database; Docker Desktop must be running when tests run |
| The user has not yet created the cloud database or provided `DATABASE_URL`; T02 and all later tasks are blocked until then | High | High | Ask at approval; the user adds the value to a git-ignored `.env` themselves |
| Cloud free-tier database sleeps when idle (cold start of several seconds) or hits connection and storage limits | Medium | High (demo) | Warm-up request before the demo; 10 s connection timeout and one retry; small pool; provider limits checked in T02 |
| Network latency to the cloud region slows page turns (NFR-006 target 500 ms) | Medium | Medium | Choose the nearest region; few queries per request; measure once in QA |
| No internet during the demo means no app data | Low | High | Offline fallback: seed an ephemeral local Docker PostgreSQL for the demo only (contradicts NFR-012 if used, so only as a declared fallback) |
| Newer package majors than I know (Next 16.5.3, React 19.3.1, TypeScript 7.1.2, ESLint 10.17.0, Vitest 5.1.2) cause surprises | Medium | Medium | Pin exact versions; verify in T02; fall back to the previous major |
| Pulling the PostgreSQL Docker image is a download that needs your approval | Low | Low | Ask at T02 |
| Seed data pulled into the MVP (FR-038) eats time | Medium | Low | Keep it lean (DEC-016); cut ladder C3 |

## Feasibility assessment (Phase 2, APPROVED 2026-12-19)
> **Superseded in part by Revision R1 (below; approved with option A).** The schedule verdict
> below was reached for the SQLite/Django-era plan. With Next.js, React, a JSON API
> and a cloud PostgreSQL, the plan is about 49 minutes over budget.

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
> The estimates in this table were approved on 2026-12-19 for the earlier stack.
> **Revision R1 gives the current estimates** (build 182 min, total 229 min) and was approved (option A) on 2026-12-19.
> Task scope, dependencies and completion criteria below still apply, except that
> T02 to T14 now mean the Next.js, React, JSON API and PostgreSQL versions.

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
**Definition:** tasks T01 to T14 deliver every Must requirement (FR-001 to FR-037) in thin form, plus the lean demo seed (FR-038, see DEC-016), then T15 and T16 verify and package it. Basic NFR-008 only: no horizontal scroll, labelled forms, keyboard-usable buttons, progress bars with text values.

**Included:** auth with two roles; Books, Users, Library, Bookmarks and Ratings CRUD; catalog and search; page-by-page reader with saved progress and resume; Continue Reading; Reader dashboard; Admin dashboard with counts, most-read and at least one activity chart; persistent database; lean seed.

## Definition of Done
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
- Should: average rating display (FR-039), Admin list search/filter (FR-040), login rate limiting and strength hint, jump-to-page and keyboard arrows (FR-041), responsive and accessibility polish beyond the basics (FR-042).
- Could: cover upload, chapters and table of contents, themes and font size, "read again", streaks, admin preview, file import.
- Testing depth: automated tests for non-critical ACs; load or performance measurement beyond a single local check (NFR-006 is checked once, informally).
- Operations: public hosting, TLS, CI pipeline, backups and restore drills (documented as limitations).
- Out of scope list from Phase 1 is unchanged.

## Revision R1: re-plan after the stack change (2026-12-19, APPROVED, option A)
Supersedes the Phase 2 schedule. The user approved it on 2026-12-19 with "Approve, option A". The Phase 2 requirements, MVP definition, Definition of Done and cut-ladder principles stay; only estimates and the stack-dependent tasks change.

**What the user changed (Phase 3 message):** (1) PostgreSQL instead of SQLite; (2) run the Docker engine; (3) no Django: Express or Next.js with React and a JSON API; (4) connect to a cloud database and no local storage.

**What I did:** started Docker Desktop (engine 28.5.1 up after about 48 s; 0 images, 13 older local volumes of about 1.08 GB that are not mine and were not touched); checked the new packages and outbound network (see "Verification evidence"). No code, no account, no cloud resource was created.

**Requirement effects:** no functional change. New NFR-012 (no persistent local data store) and AC-054 added from the user's message. AC-006 keeps its original wording (a JSON API does return 401).

### Revised estimates (all estimates, lower confidence than Phase 2)
| ID | Task | Phase 2 est. | R1 est. | Why it grows |
|---|---|---:|---:|---|
| T01 | Phase 3 design (revised) | 8 | 8 | same |
| T02 | Skeleton: Next.js + TypeScript, `pg` pool to the cloud DB, SQL migration runner, lint/format/typecheck/test scripts, ephemeral test-DB script | 12 | 20 | TypeScript and Next tooling, cloud connection, migration runner. **Blocked until you supply `DATABASE_URL`** |
| T03 | Auth: sessions table, Argon2id, guards, Origin check, React forms and auth context | 15 | 22 | API plus UI plus session code that Django gave for free |
| T04 | Books: admin API and React forms, page split | 15 | 22 | two layers instead of generic views |
| T05 | Catalog and search: API and UI | 8 | 12 | |
| T06 | Reader: API, React reader, resume, auto status, activity | 18 | 22 | |
| T07 | Library: API and UI | 8 | 12 | |
| T08 | Reader home | 5 | 6 | |
| T09 | Reader dashboard | 7 | 9 | |
| T10 | Users: admin API and forms | 8 | 12 | |
| T11 | Bookmarks | 7 | 9 | |
| T12 | Ratings | 4 | 5 | |
| T13 | Admin dashboard and SVG charts | 12 | 15 | |
| T14 | Demo seed (against the cloud DB) | 6 | 8 | network round trips |
| | **Build subtotal** | **133** | **182** | |
| T15 | QA and hardening | 20 | 20 | |
| T16 | README, demo script, rehearsal | 12 | 12 | |
| T17 | Buffer | 15 | 15 | |
| | **Total** | **180** | **229** | **about 49 over the 3-hour budget** |

### Options to recover (your decision; I will not cut Must items on my own)
- **A. Extend the budget** to about 230 minutes. Keeps every Must item.
- **B. Keep 180 minutes and cut scope.** The existing cut ladder C1 to C5 saves about 20 min. Dropping both Bookmarks and Ratings (Must items in the assignment) saves about 14 more. That reaches about 195, **still about 15 over**, so B alone does not fit.
- **C. Hybrid:** about 200 minutes plus the cut ladder, deferring bookmarks note editing and the second chart.
- Not a lever: switching between Next.js and Express does not shorten this much (Express plus React needs two projects).

**Decision (2026-12-19): option A.** The budget is about 230 minutes and every Must item stays. Elapsed time is still unknown, and the extra time is the user's call. The cut ladder C1 to C5 (about 20 min) remains available if checkpoints slip.

### Re-based checkpoints (estimates, cumulative minutes from the start of T01)
| Task | Est. | Cum. | Checkpoint |
|---|---:|---:|---|
| T01 design | 8 | 8 | |
| T02 skeleton | 20 | 28 | Starts only after the user provides `DATABASE_URL` |
| T03 auth | 22 | 50 | |
| T04 books | 22 | 72 | |
| T05 catalog | 12 | 84 | |
| T06 reader | 22 | 106 | **CP1:** headline feature works. If actual is past about 125, apply cut ladder C1 to C3 |
| T07 library | 12 | 118 | |
| T08 home | 6 | 124 | |
| T09 reader dashboard | 9 | 133 | |
| T10 users | 12 | 145 | |
| T11 bookmarks | 9 | 154 | |
| T12 ratings | 5 | 159 | **CP2:** all Reader features. If actual is past about 180, apply C4 and C5 |
| T13 admin dashboard | 15 | 174 | |
| T14 demo seed | 8 | 182 | **CP3:** feature freeze at 182, or at actual minute 200 at the latest |
| T15 QA | 20 | 202 | **CP4:** Critical and High defects fixed |
| T16 README, demo | 12 | 214 | |
| T17 buffer | 15 | 229 | |

## Design (Phase 3, REVISED, APPROVED 2026-12-19)
This replaces my earlier Django design (kept in DECISION_LOG as the alternative the user eliminated).

### 1. Stack selection
**Proposed:** **Next.js (App Router) with React and TypeScript**, Node 24, **JSON API** in Next route handlers under `/api/*`, **PostgreSQL in the cloud**, `pg` driver, `zod` validation, `@node-rs/argon2` for Argon2id, Vitest, ESLint, Prettier. No CSS framework, no chart library, no ORM.

Versions published today (read-only `npm view`, nothing installed): Next 16.5.3, React 19.3.1, TypeScript 7.1.2, ESLint 10.17.0, Vitest 5.1.2, `pg` 8.23.1, `zod` 4.6.7, `@node-rs/argon2` 2.2.2, Express 5.3.0, Vite 8.4.4. **Several of these major versions are newer than what I know well** (my knowledge ends around mid-2026), so API details may differ from my expectations. Mitigation: pin exact versions, verify in T02 by running install, type-check, lint and a test, and fall back to the previous major (for example TypeScript 5.x, Next 15) if T02 shows problems.

| Criterion (weight) | Next.js + React + JSON API | Express + React (Vite) + JSON API |
|---|---:|---:|
| Requirement fit (30%) | 5 | 5 |
| Delivery speed (25%) | 4 | 3 |
| Reliability/risk (20%) | 3 | 4 |
| Maintainability (15%) | 4 | 3 |
| Familiarity/tool availability (10%) | 3 | 3 |
| **Weighted score** | **4.0** | **3.8** |

Subjective scores, a near tie. Next.js wins on one project, one dev server, one origin (no CORS or proxy) and built-in routing. Express plus React wins on being more explicit and stable (my reliability score), but needs two projects and a proxy. **If you prefer Express, say so; the data model, API and tasks stay the same.**

**Database:** PostgreSQL hosted by a cloud provider; the app runs on your machine and connects over TLS. **Recommended provider: Neon** (free tier, plain Postgres connection string, no card needed as far as I know, branches for a separate database). Alternatives: Supabase, Railway, Aiven. **You create the account and put the connection string in a git-ignored `.env` yourself; I never see or handle the credential.** Outbound TCP 5432 and 443 from this machine both work (checked against a public test host with no data sent). Not verified: the provider's free-tier limits and region latency.

**Docker's role (proposed reconciliation of "run Docker" and "no local storage"):** the cloud database holds all real data. Docker runs an **ephemeral** PostgreSQL container used **only for automated tests**: no volume, data directory on tmpfs, bound to 127.0.0.1, throwaway random password, destroyed after the run. This keeps destructive tests away from the cloud database and leaves nothing on disk. The `postgres` image must be downloaded once; I will ask before pulling it (T02). If you do not want even this, tests would use a second cloud database instead (slower, needs another connection string).

**"No local storage" (NFR-012), as I read it:** no database file, no Docker volume, no uploaded files, no browser `localStorage`/`sessionStorage`/IndexedDB for application data, and no log files; progress and sessions live only in the cloud database, and the browser holds only an HttpOnly session cookie.

### 2. Architecture and components
One Next.js process serves the React pages and the JSON API. No separate API server, no microservices, no queue.

```
Browser (React pages)  --fetch JSON + session cookie-->  Next.js route handlers
                                                         guards -> zod validation -> services -> pg pool --TLS--> Cloud PostgreSQL
```

| Part | Responsibility |
|---|---|
| `src/app/**/page.tsx` | React pages and layouts (client components that call the API) |
| `src/app/api/**/route.ts` | Thin JSON handlers: authenticate, authorize, validate, call a service, shape the response |
| `src/server/*.ts` | Business rules as plain functions: `books`, `users`, `library`, `reading` (progress), `bookmarks`, `ratings`, `stats`, `pagesplit` |
| `src/lib/` | `db` (pool, query and transaction helpers), `session`, `guards`, `errors`, `logger`, `http` helpers |
| `db/migrations/*.sql` | Versioned SQL migrations, applied by a small runner script |
| `scripts/` | `migrate`, `seed-admin`, `seed-demo`, `test-db` (Docker up/down) |

Dependency direction: routes call services, services call `db`; services never import routes. No repository, factory or dependency-injection layer (YAGNI).

### 3. Data model (PostgreSQL)
```mermaid
erDiagram
  USERS ||--o{ SESSIONS : has
  USERS ||--o{ LIBRARY_ENTRIES : owns
  BOOKS ||--o{ LIBRARY_ENTRIES : "added as"
  BOOKS ||--|{ PAGES : contains
  LIBRARY_ENTRIES ||--o{ BOOKMARKS : has
  LIBRARY_ENTRIES ||--o| RATINGS : has
  USERS ||--o{ READING_ACTIVITY : logs
  BOOKS ||--o{ READING_ACTIVITY : "logged for"
```

| Table | Columns and constraints |
|---|---|
| `users` | id (bigint identity PK); email (text, unique index on `lower(email)`); name (1 to 100); password_hash; role (`ADMIN` or `READER`, check); created_at (timestamptz) |
| `sessions` | id (SHA-256 of the cookie token, PK); user_id (FK, cascade); created_at; expires_at; index on user_id and expires_at |
| `books` | id; title (1 to 200); author (1 to 100); category (1 to 50); cover_url (null or http/https up to 2048); created_at; updated_at |
| `pages` | book_id (FK, cascade); number (>= 1); text (1 to 5,000 characters); PK (book_id, number) |
| `library_entries` | id; user_id (FK, cascade); book_id (FK, cascade); status (`PENDING`, `READING`, `COMPLETED`, check); last_page (>= 1, default 1); furthest_page (>= 0, default 0); added_at; last_read_at (null); completed_at (null); unique (user_id, book_id) |
| `bookmarks` | id; entry_id (FK, cascade); page (>= 1); note (up to 255, null); created_at; unique (entry_id, page) |
| `ratings` | entry_id (PK and FK, cascade); value (smallint, check 1 to 5); updated_at |
| `reading_activity` | id; user_id (FK, cascade); book_id (FK, cascade); page; read_at (timestamptz); indexes on read_at, (user_id, read_at), book_id |

Design notes (unchanged in spirit from the earlier design):
- **Page count N is derived** with a count over `pages`.
- **Cascades implement BR-12.** Removing a library entry deletes its progress, bookmarks and rating but **keeps** `reading_activity` (DEC-018).
- **Bookmarks store a page number**, so rebuilding a book's pages on edit is safe. A bookmark beyond a shrunken book opens the last page.
- **Metrics:** total pages read = sum of `furthest_page`; most-read = distinct users per book in `reading_activity`, ties by event count, then title; active users = distinct users with activity in the last 7 days; books being read = distinct books with a `READING` entry; pages per day = activity grouped by `date_trunc('day', read_at AT TIME ZONE 'Asia/Kolkata')`, zero-filled (A-13). Stats functions take `now` as a parameter, so the 6-day and 8-day boundary test (AC-046) needs no clock tricks.
- **Search** uses `ILIKE` with `%`, `_` and `\` escaped in application code; Postgres handles case-insensitivity beyond plain English letters.
- **Progress rules** (one transaction, row locked with `SELECT ... FOR UPDATE`): *open* creates the entry as `READING` or turns `PENDING` into `READING`, and records the first view; *turn* accepts an integer from 1 to N only, sets `last_page`, raises `furthest_page`, sets `last_read_at`, adds an activity row only when the page changed or on the first view, and sets `COMPLETED` on page N (never reverted automatically); *resume* shows `min(last_page, N)`; a manual status change never moves the page.

### 4. API contract (JSON, session cookie)
**Conventions:** request and response bodies are JSON. Lists are paginated: `?page=` and `?pageSize=` (default 12, maximum 50) returning `{ items, page, pageSize, total }`. **Errors** use one shape: `{ "error": { "code": "VALIDATION", "message": "...", "fields": { "email": "..." } } }`.
**Status codes:** 200, 201 created, 204 no content, 400 invalid input, 401 not signed in, 403 wrong role, 404 missing or not yours, 409 conflict (duplicate email, duplicate bookmark), 503 database unreachable, 500 unexpected (generic message). `PUT` and `DELETE` are idempotent.

| Method and path | Who | Purpose |
|---|---|---|
| `POST /api/auth/signup` | public | Create a Reader (name, email, password) |
| `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me` | public / signed in | Session |
| `GET /api/books`, `GET /api/books/:id`, `GET /api/categories` | Reader | Catalog, search (`q`, `category`), detail |
| `PUT /api/books/:id/rating` | Reader | Give or change a rating `{ value }` |
| `GET /api/library`, `POST /api/library` `{ bookId }` | Reader | List, add (Pending) |
| `PATCH /api/library/:bookId` `{ status }`, `DELETE /api/library/:bookId` | Reader | Set status, remove |
| `POST /api/library/:bookId/open` | Reader | Start or continue; returns the reading payload |
| `GET /api/read/:bookId` | Reader | Saved page text and progress |
| `PUT /api/read/:bookId/position` `{ page }` | Reader | Turn to an absolute page; returns the new reading payload |
| `GET/POST /api/bookmarks`, `PATCH/DELETE /api/bookmarks/:id` | Reader | Bookmarks CRUD |
| `GET /api/me/home`, `GET /api/me/dashboard` | Reader | Continue Reading, dashboard |
| `GET/POST /api/admin/books`, `GET/PUT/DELETE /api/admin/books/:id` | Admin | Books CRUD (content is one text with pages separated by a line `---PAGE---`) |
| `GET/POST /api/admin/users`, `GET/PATCH/DELETE /api/admin/users/:id` | Admin | Users CRUD, BR-13 enforced |
| `GET /api/admin/stats` | Admin | Totals, most-read, per-day activity |

**Reading payload:** `{ bookId, title, page: { number, text }, totalPages, status, percent }`.

**Page-turn flow (DEC-017):** the React reader shows a page only **after** the server confirms it, using the payload returned by `PUT .../position`. Buttons are disabled while a request is in flight, and the target page is absolute, so double clicks and ordering races cannot corrupt progress (AC-030). If the request fails, an error banner appears and the previously confirmed page stays on screen (AC-031).

### 5. Frontend routes and state
| Route | Who | Content |
|---|---|---|
| `/login`, `/signup` | public | Forms |
| `/` | Reader (Admin is redirected to `/admin`) | Continue Reading |
| `/books`, `/books/[id]` | Reader | Catalog and search, detail with add, rating |
| `/read/[bookId]` | Reader | Reader with Next/Previous, bookmark current page |
| `/library`, `/dashboard`, `/bookmarks` | Reader | Library, dashboard, bookmarks |
| `/admin`, `/admin/books`, `/admin/books/new`, `/admin/books/[id]/edit`, `/admin/users`, `/admin/users/new`, `/admin/users/[id]/edit` | Admin | Dashboard and CRUD forms |

- **State:** server state through one small `useApi` hook (loading, error, data); the current user from `/api/auth/me` in a React context. No Redux, no data-fetching library, and **no browser storage** (NFR-012).
- **Charts:** a React component draws SVG bars with a visible data table for accessibility.
- **Styling:** one hand-written CSS file; mobile first; buttons at least 44 px tall.
- **UI states:** explicit loading, empty and error states; zero totals render as `0`.
- Page protection in the UI is only a convenience (a redirect when `/api/auth/me` returns 401). **Real authorization is in the API.**

### 6. Validation and security boundaries
| Layer | Role |
|---|---|
| HTML attributes | Usability only |
| `zod` schemas in each handler | Authoritative validation: the Phase 1 limits table |
| Service guards | Page range, ownership, last-Admin rule |
| Database constraints | Last line: unique, FK, check |

| Concern | Design |
|---|---|
| Authentication | Argon2id (`@node-rs/argon2`); password 8 to 128 characters; generic login error |
| Sessions | Opaque random token in an HttpOnly, SameSite=Lax, Secure (outside local dev) cookie; only its SHA-256 is stored; expiry 14 days; checked in the database on every request, so deleting a user or changing a role takes effect at once (AC-017). No JWT (DEC-022) |
| Authorization | Every handler is wrapped by a guard that declares its role (`PUBLIC`, `READER`, `ADMIN`); Reader on `/api/admin/*` gets 403, Admin on reader routes gets 403 (A-04). Next middleware only does an optimistic redirect; it is not the security boundary |
| Data isolation | Every reader query filters by the session user id; others' ids return 404 |
| CSRF | SameSite=Lax cookie plus a required matching `Origin` header (or `Sec-Fetch-Site: same-origin`) on POST, PUT, PATCH, DELETE; JSON content type required |
| XSS | React escapes output; `dangerouslySetInnerHTML` is not used (grep in QA); book text rendered as plain text; response headers `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy` set in `next.config` |
| SQL injection | Parameterized queries only; a single query helper; no string-built SQL (grep in QA); LIKE wildcards escaped |
| Cover URLs | http/https allow-list; `referrerPolicy="no-referrer"` on the image |
| Secrets | `DATABASE_URL`, seed passwords and the like only in environment variables or a git-ignored `.env`; `.env.example` has placeholders; no credential has a default in code; the cloud connection requires TLS |
| Request limits | Body size capped at 2.5 MB in a shared helper; page and length limits from the validation table; list page size capped at 50 |
| Known gaps | No login rate limiting (FR-041), no CSP header, no least-privilege database role beyond the provider default; documented as limitations |

### 7. Error handling
- One `handle()` wrapper maps typed errors (validation, unauthenticated, forbidden, not found, conflict) to the status codes and error shape above.
- Unexpected errors return a generic 500 with a request id; the full error goes to the log only.
- **Cloud database failures:** the pool has a 10 s connection timeout and a 10 s statement timeout; reads retry once on a connection error; a final failure returns 503 and the UI shows "Cannot reach the database, try again" (never a silent failure).
- Multi-row writes (book plus pages, progress plus activity, user delete, seeding) run in a transaction; connections are always released.
- The reader never shows an unconfirmed page (see page-turn flow).

### 8. Logging
Console only, JSON lines with timestamp, level, event and request id (no files, NFR-012). Audit events: login success and failure (user id if known, **no email or password**), Admin create/update/delete of books and users (actor id, action, target id). Never logged: passwords, hashes, session tokens, request bodies, book text, `DATABASE_URL`.

### 9. Test strategy
- **Tools:** Vitest; handler-level integration tests call the exported route handlers with `Request` objects against the **ephemeral Docker PostgreSQL** (not the cloud DB). Tests refuse to run unless `TEST_DATABASE_URL` points at `localhost` or `127.0.0.1` and differs from `DATABASE_URL`.
- **Static checks:** `tsc --noEmit` (type check), ESLint with `eqeqeq` (Rulebook section 3), Prettier check.
- **Automated critical set (DEC-015):** AC-001, 003, 004, 006, 007, 020, 027, 028, 030, 032, 034, 042, 043, 046. A **route sweep test** finds every `route.ts` file and calls each method anonymously (expect 401 unless on the public allow-list) and as the wrong role (expect 403); AC-030 repeats the same target page and checks the stored page and activity count; stats tests use exact fixtures and pass `now`.
- **Manual (T15):** checklist in `docs/TEST_PLAN.md` for UI criteria (two-browser resume AC-029, 375 px AC-052, charts AC-049, confirmations, restart AC-050) and for the cloud path (cold start, offline behaviour).
- **Not covered:** browser automation. Only executed tests are reported.

### 10. Project structure
```
<repo root>                       (today the "Delhi police" folder)
  package.json  package-lock.json  tsconfig.json  next.config.ts
  eslint.config.mjs  .prettierrc  vitest.config.ts
  .env.example  .gitignore  README.md
  db/migrations/0001_init.sql ...
  scripts/        migrate.ts  seed-admin.ts  seed-demo.ts  test-db.ps1
  src/app/        layout.tsx  page.tsx  login/ signup/ books/ read/ library/ dashboard/ bookmarks/ admin/
  src/app/api/    auth/ books/ library/ read/ bookmarks/ me/ admin/   (route.ts files)
  src/server/     books.ts users.ts library.ts reading.ts bookmarks.ts ratings.ts stats.ts pagesplit.ts
  src/lib/        db.ts session.ts guards.ts errors.ts logger.ts http.ts
  src/components/ BookCard ProgressBar BarChart Pagination ...
  src/styles/     app.css
  tests/          api/  server/  routes-sweep.test.ts
  docs/           TEST_PLAN.md (created in T15)
  ai_agent_assessment_kit/        existing kit and project documents (kept as is)
```
- **OneDrive:** `node_modules` and `.next` are very large and would sync constantly. Proposed: create them as junctions that point outside OneDrive (verified in T02), or move the working copy outside OneDrive. Your call (section 11).
- **Configuration variables:** `DATABASE_URL` (secret, from your provider), `TEST_DATABASE_URL` (set by the test script for the session), `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `DEMO_USER_PASSWORD`, `LOG_LEVEL`. No credential has a default in code.
- **Seeding:** `seed-admin` is idempotent; `seed-demo --reset` refills demo data (books from public-domain or self-written text, Readers, 14 days of activity) in the cloud database.

### 11. Items approved by the user on 2026-12-19 ("Approve, option A")
The user approved the design as proposed, so these stand as written, except that the cloud account and `DATABASE_URL` are still to be provided by the user:
1. **Next.js over Express** (near tie, section 1).
2. **Cloud provider:** Neon recommended. You create the account and set `DATABASE_URL` yourself.
3. **"No local storage" meaning** (NFR-012, section 1) and **Docker used only for an ephemeral test database** (image download approved separately at T02).
4. **Schedule:** option A, B or C in Revision R1 (the plan is about 49 minutes over budget otherwise).
5. **OneDrive:** junctions for `node_modules` and `.next`, or move the repo outside OneDrive.
6. **Dependencies:** `next`, `react`, `react-dom`, `pg`, `zod`, `@node-rs/argon2`; dev: `typescript`, `eslint` (+ Next config), `prettier`, `vitest`, type packages. No ORM, no UI or chart library.
7. **Version risk:** several majors are newer than my knowledge (section 1); fallback to the previous major if T02 fails.
8. **Time zone `Asia/Kolkata`** for day buckets (A-13, unchanged) and **sign-up redirects to login** (AC-001 as written).

## Approved technical decisions
**APPROVED by the user on 2026-12-19 (Phase 3, revised design).** Exact package versions are pinned and verified in T02; if T02 shows a problem, the previous major is used and the change is logged.
- Language/runtime: TypeScript on Node 24
- Frontend: React with Next.js (App Router), plain CSS, SVG charts
- Backend: Next.js route handlers (JSON API), `zod` validation, opaque database sessions
- Database: PostgreSQL in the cloud (provider proposed: Neon); ephemeral Docker PostgreSQL for tests only
- Libraries: `pg`, `zod`, `@node-rs/argon2`; dev tooling listed in section 11
- Architecture: single Next.js application, services layer, SQL migrations
- Deployment target: the app runs locally for the demo (internet needed for the cloud database); hosting the app in the cloud is not requested and is deferred [A-11]
See DECISION_LOG.md for rationale and opportunity costs (DEC-002, DEC-003, DEC-017 to DEC-022).

## Commands
**Planned, not yet run:** no project files exist yet. Each is verified and the real output recorded when the skeleton task (T02) is done.
- Install: `npm install` (commit `package-lock.json`)
- Configure: copy `.env.example` to `.env` and fill in `DATABASE_URL` yourself
- Migrate and seed: `npm run db:migrate`, `npm run db:seed-admin`, `npm run db:seed-demo`
- Development: `npm run dev`
- Test: start the test database with `scripts/test-db.ps1 up`, then `npm test`, then `scripts/test-db.ps1 down`
- Lint/format: `npm run lint`, `npm run format:check`
- Type-check: `npm run typecheck`
- Build: `npm run build`

## Current status
- Completed: Phase 0 inspection. Git repo initialized on `main`, `origin` linked to `BhaveshBhardwaj/Reading-portal`, `.gitignore` and the assessment kit committed (2 local commits, not pushed). Phase 1 requirements drafted.
- In progress: nothing. Phase 3 design and schedule option A are approved; waiting for the Phase 4 (project skeleton) prompt. Docker Desktop was started on request and is running (engine 28.5.1).
- Blocked on the user: the cloud PostgreSQL account and `DATABASE_URL` (Q-08). T02 cannot finish its database checks without it.
- Not started: setup (T02) onward, all implementation, tests, README.
- Task status: T00 done (Phases 0 to 2). T01 done (design approved). T02 to T17 not started. Actual minutes used so far: not measured.
- Known bugs: none (no code).

## Verification evidence
| Check | Command/method | Actual result | Date |
|---|---|---|---|
| Startup | | Not run (no code) | |
| Tests | | Not run (no code) | |
| Lint/type-check | | Not run (no code) | |
| Build | | Not run (no code) | |

Documentation-only checks so far: tools found (Node 24.11.0, npm 11.6.1, Python 3.10.11 and 3.13.7, Java 17, Rust 1.90, Docker 28.5.1, Git 2.51.0); remote repo had no branches (2026-12-19). Phase 3 revision checks (2026-12-19, nothing installed): `Start-Process` Docker Desktop, then `docker info` returned server version 28.5.1 after about 48 s (images 0; 13 older local volumes, about 1.08 GB, not mine, untouched); `npm view` shows Next 16.5.3, React 19.3.1, Express 5.3.0, Vite 8.4.4, `pg` 8.23.1, `zod` 4.6.7, `@node-rs/argon2` 2.2.2, `argon2` 0.45.3, `bcryptjs` 3.0.3, Vitest 5.1.2, TypeScript 7.1.2, ESLint 10.17.0, Prettier 3.10.3 (Next requires Node >= 20.9.0; installed Node is 24.11.0); outbound TCP 5432 and 443 to a public test host both reachable (`Test-NetConnection`, no data sent). Earlier Django-era check (superseded): Django 5.2.20 and 6.1.4, argon2-cffi 25.1.0. Phase 2 environment checks (2026-12-19): `npm ping` PONG 361 ms; Docker engine not running; dev ports free; 137 GB free; `sqlite3` present in both Pythons; `node:sqlite` present but experimental.

## Known limitations and risks
- Requirements are accepted but rest on assumptions A-01 to A-12 (accepted as defaults, not independently validated against the assessor's expectations).
- Time estimates are unverified. The Phase 2 plan fits 180 minutes on paper (133 build, 20 QA, 12 docs and demo, 15 buffer) but only after trimming the Phase 1 estimate of 195 minutes; a 20% build overrun would exceed the buffer.
- Design limitations (proposed): the app depends on internet access and on a cloud free tier (cold starts, connection limits); no login rate limiting, no CSP header, no least-privilege database role beyond the provider default; the app runs on the Next.js development server for the demo, not a production deployment; categories are case-sensitive free text; a Completed book moved back shows its current page with a Completed badge; no browser automation tests.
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
