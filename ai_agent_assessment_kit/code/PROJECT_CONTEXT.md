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
> time, so the plan is sized against the full 180 minutes. Next: Phase 3 design.
> Items tagged `[A-xx]` are accepted assumptions; `[Q-xx]` questions are
> resolved in "Assumptions and open questions" below.

## Overview
- Project name: Online Reading Portal (Kindle-style). GitHub repo: `BhaveshBhardwaj/Reading-portal` (was empty when linked).
- Problem statement: Simple reading sites forget where the reader stopped, so the reader has to find the page again each time. Build a web portal where users read books online page by page, with progress remembered on the server.
- Target users: **Reader** (browses, reads, tracks own progress) and **Admin** (manages books and users, watches portal usage).
- Main user outcome: A Reader opens a book and lands on the page they left, even after logout or on another device.
- Time budget: 3 hours in total (from the assignment). AI tools are allowed.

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
- A-11 The demo runs locally; a public deployment is not required.
- A-12 Demo books use public-domain or self-written text so there is no copyright issue.

**Questions and resolutions** (the user answered "Approve defaults", so each default below is the accepted answer):
- Q-01 Login identifier: **email** (RESOLVED, default).
- Q-02 Reading a book auto-adds it to the library (BR-14) (RESOLVED, default).
- Q-03 Admin enters book content as pasted text split into pages by a marker; no file import in the MVP (RESOLVED, default).
- Q-04 Admins do not read books; no preview in the MVP (RESOLVED, default).
- Q-05 "Active user" and "most-read" use the BR-07 and BR-08 definitions (RESOLVED, default).
- Q-06 The 3-hour budget includes planning and design phases, as the estimate assumes (RESOLVED, default). The user has not told me when the clock started, so remaining time is not tracked here.
- Q-07 Stack and database preference: **still open**. The "defaults" answer gave no stack, so it is decided in Phase 3 and needs the user's approval there.

**Dependencies:** a runtime and database engine on this machine (Node 24, Python 3.10/3.13, Java 17, Rust and Docker are installed; no standalone DB servers); a modern browser; the GitHub repo for hosting code; no external services needed.

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| 3-hour budget too tight for all 9 areas | High | High | Thin vertical slices; shared CRUD patterns; a stated cut line (DEC-013) |
| Resume/page-save race gives wrong page | Medium | High | Serial saves from the client; server stores the latest request; test AC-030 |
| Authorization gaps (Reader sees admin or other users' data) | Medium | High | Central role check; route-by-route test (AC-006, AC-020) |
| Dashboards disagree with the assessor's definitions | Medium | Medium | Definitions written down here; ask in Q-05; show the definition in the UI |
| Empty charts in the demo | High | Medium | Seed 2 weeks of reading history (FR-038) |
| Scope creep (upload, EPUB, chapters, themes) | Medium | Medium | Out-of-scope list and DEC-001 |
| AI-generated code has defects | Medium | Medium | Review diffs, run tests, report only executed results (Rulebook section 14) |
| Repo inside OneDrive: sync locks on `node_modules`, `.git`, SQLite files | Medium | Low to Medium | Keep dependencies out of the synced folder or exclude them from sync |
| Demo breaks on stage | Low | High | Freeze features early (DEC-007); keep a recorded fallback |
| Estimates are unmeasured; a 20% build overrun exceeds the 15-minute buffer | High | High | Checkpoints CP1 to CP4 and the cut ladder C1 to C5 (Phase 2 plan, DEC-014) |
| Elapsed time for Phases 0 to 2 is unknown (not given at approval), so the real remaining budget is unknown | Medium | Medium | Plan is sized against the full 180 min; if the user later reports a large elapsed time, re-plan the buffer and apply the cut ladder early |
| Docker engine is not running (checked 2026-12-19) | Certain today | Low with an embedded DB; Medium with a server DB | Phase 3 prefers an embedded database unless a server DB is justified; Docker Desktop would need starting first |
| Node's built-in SQLite is flagged experimental | Low | Low | If Node is chosen, weigh a stable SQLite library against a new dependency in Phase 3 |
| Seed data pulled into the MVP (FR-038) eats time | Medium | Low | Keep it lean (DEC-016); cut ladder C3 |

## Feasibility assessment (Phase 2, APPROVED 2026-12-19)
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

## Approved technical decisions
Nothing is approved yet. All of these are decided in Phase 3.
- Language/runtime: not decided
- Frontend: not decided
- Backend: not decided
- Database: not decided (must be a persistent database, FR-037)
- Libraries: not decided
- Architecture: not decided (a single deployable app is the likely direction; see DEC-002 when written)
- Deployment target: local run for the demo [A-11]
See DECISION_LOG.md for rationale and opportunity costs.

## Commands
Not available yet: no package manifest or code exists.
- Install:
- Development:
- Test:
- Lint/format:
- Type-check:
- Build:

## Current status
- Completed: Phase 0 inspection. Git repo initialized on `main`, `origin` linked to `BhaveshBhardwaj/Reading-portal`, `.gitignore` and the assessment kit committed (2 local commits, not pushed). Phase 1 requirements drafted.
- In progress: nothing. Phase 2 plan approved; waiting for the Phase 3 (design) prompt.
- Not started: design (Phase 3), setup, all implementation, tests, README.
- Task status: T00 done (Phases 0 to 2). T01 to T17 not started. Actual minutes used so far: not measured.
- Known bugs: none (no code).

## Verification evidence
| Check | Command/method | Actual result | Date |
|---|---|---|---|
| Startup | | Not run (no code) | |
| Tests | | Not run (no code) | |
| Lint/type-check | | Not run (no code) | |
| Build | | Not run (no code) | |

Documentation-only checks so far: tools found (Node 24.11.0, npm 11.6.1, Python 3.10.11 and 3.13.7, Java 17, Rust 1.90, Docker 28.5.1, Git 2.51.0); remote repo had no branches (2026-12-19). Phase 2 environment checks (2026-12-19): `npm ping` PONG 361 ms; Docker engine not running; dev ports free; 137 GB free; `sqlite3` present in both Pythons; `node:sqlite` present but experimental.

## Known limitations and risks
- Requirements are accepted but rest on assumptions A-01 to A-12 (accepted as defaults, not independently validated against the assessor's expectations).
- Time estimates are unverified. The Phase 2 plan fits 180 minutes on paper (133 build, 20 QA, 12 docs and demo, 15 buffer) but only after trimming the Phase 1 estimate of 195 minutes; a 20% build overrun would exceed the buffer.
- The "kit" files live in `ai_agent_assessment_kit/code/`, not `./code/` as the prompts say. This file is edited in place there.
- The Git author email was set for this repo only; the global config still has a placeholder.

## Demo plan (draft)
- Startup: one documented command sequence from the README (to be written).
- Demo data: 1 Admin, 2 to 3 Readers, 6 to 8 short public-domain or self-written books, 2 weeks of seeded reading history.
- Primary user journey: Reader logs in, sees Continue Reading, reads a few pages, logs out, logs in from a second browser, and resumes on the same page.
- Differentiating feature: server-side resume across devices, backed by the Admin dashboard's activity charts.
- Fallback: a seeded database snapshot and a short recorded run-through.

## Update rules
- Update after each accepted phase or meaningful implementation slice.
- Never mark a requirement/test complete without evidence.
- Never record credentials, API keys, passwords or private secrets.
