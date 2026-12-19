# Project Context

Keep this file current between AI-agent iterations. Do not put secrets here.
Distinguish verified facts from assumptions.

> **Phase status:** Phase 0 (inspect) done. Phase 1 (requirements) **ACCEPTED**
> by the user on 2026-12-19 ("Approve defaults"): requirements FR/NFR/BR, the
> acceptance criteria and assumptions A-01 to A-12 stand as written. No
> application code exists yet. No stack is chosen yet (Phase 3).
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

## MVP (realistic for 3 hours)
**Definition:** all Must requirements in thin form (plain, responsive UI; one chart plus a most-read list is acceptable; no Should or Could items) with acceptance criteria AC-001 to AC-053 either passing or explicitly reported as not tested.

**Slice order** (each slice leaves the app runnable). Times are my estimates, not measurements:
| # | Slice | Covers | Est. min |
|---|---|---|---:|
| 0 | Plan, design and approval (Phases 2 and 3) | n/a | 15 |
| 1 | Skeleton, DB schema, config, lint/test scripts | NFR-004, 010, 011 | 15 |
| 2 | Auth, roles, seed Admin | FR-001 to 005 | 20 |
| 3 | Books CRUD with pages | FR-006 to 009 | 20 |
| 4 | Catalog, search, reader with Next/Previous, saved page, resume, auto status | FR-024 to 029 | 25 |
| 5 | Library CRUD and Reader home "Continue Reading" | FR-014 to 017, 030 | 20 |
| 6 | Reader dashboard | FR-031 to 033 | 10 |
| 7 | Users CRUD (Admin) | FR-010 to 013 | 10 |
| 8 | Bookmarks and ratings | FR-018 to 023 | 15 |
| 9 | Admin dashboard and charts, activity log | FR-034 to 036 | 15 |
| 10 | Seed/demo data | FR-038 | 10 |
| 11 | QA, hardening, fixes (Phase 8) | AC list | 15 |
| 12 | README, demo script (Phase 9) | NFR-011 | 5 |
| | **Total** | | **195** |

Honest reading: the bottom-up estimate is about **15 minutes over the 180-minute budget**. Slices 0 to 5 contain the headline feature (resume) and come first. The cut line if time runs short is in DEC-013.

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
- In progress: nothing. Phase 1 accepted; waiting for the Phase 2 (feasibility and planning) prompt.
- Not started: Phase 2 plan, design (Phase 3), setup, all implementation, tests, README.
- Known bugs: none (no code).

## Verification evidence
| Check | Command/method | Actual result | Date |
|---|---|---|---|
| Startup | | Not run (no code) | |
| Tests | | Not run (no code) | |
| Lint/type-check | | Not run (no code) | |
| Build | | Not run (no code) | |

Documentation-only checks so far: tools found (Node 24.11.0, npm 11.6.1, Python 3.10.11 and 3.13.7, Java 17, Rust 1.90, Docker 28.5.1, Git 2.51.0); remote repo had no branches (2026-12-19).

## Known limitations and risks
- Requirements are accepted but rest on assumptions A-01 to A-12 (accepted as defaults, not independently validated against the assessor's expectations).
- Time estimates are unverified; the plan is already about 15 minutes over budget.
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
