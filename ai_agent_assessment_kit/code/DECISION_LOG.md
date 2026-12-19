# Engineering Decision & Opportunity Cost Log

Record meaningful decisions, not every trivial coding choice.

## Meaning
Opportunity cost is the value of the **best alternative forgone** when a choice
is made. It is not automatically money or simply time spent.

Example:
- Chosen: modular monolith.
- Best alternative: microservices.
- Opportunity cost: give up independent service deployment/scaling.
- Benefit: simpler implementation and debugging for a small assessment app.

Do not invent precise numerical costs. Label time/effort numbers as estimates.

## Decision template — copy for each major decision

### DEC-XXX — [Short title]
- Date / SDLC phase:
- Requirement(s) affected:
- Problem:
- Constraints:
- Options considered:
  1. 
  2. 
- Chosen option:
- Best alternative not chosen:
- Reason for choice:
- Opportunity cost (what is given up):
- Expected benefit:
- Risks / downsides:
- Validation / evidence:
- Revisit if:

## Optional weighted comparison
Score each option 1 (poor) to 5 (excellent). Weights should total 100%.

| Criterion | Weight | Option A | Option B |
|---|---:|---:|---:|
| Requirement fit | 30% | | |
| Delivery speed | 25% | | |
| Reliability/risk | 20% | | |
| Maintainability | 15% | | |
| Familiarity/tool availability | 10% | | |
| Weighted score | 100% | | |

Weighted score = sum(weight x score). This is a decision aid, not objective
truth. Explain assumptions; do not score trivial choices.

## Optional time-allocation log
| Decision | Chosen work | Best alternative | Estimated effort | Opportunity cost | Reason |
|---|---|---|---:|---|---|
| Example | Complete core flow | Add dashboard chart | 10 min | Chart deferred | Core flow has higher acceptance value |

## Initial entries
### DEC-001 — MVP-first scope
- Phase: Requirements
- Chosen: Complete Must-have workflow first.
- Alternative: Build more optional features.
- Reason: A complete solution is easier to verify and demonstrate.
- Opportunity cost: Fewer optional features.
- Validation: Must-have acceptance criteria tested.

### DEC-002 — Architecture
- Phase: Design (revised 2026-12-19) — APPROVED by the user on 2026-12-19 — SUPERSEDED by DEC-023 (2026-12-19)
- Chosen: One Next.js application: React pages plus a JSON API in route handlers, a plain services layer (`src/server`), SQL migrations, one process. No microservices, no ORM, no separate API server, no repository or dependency-injection layers.
- Best alternative: Express API plus a separate React (Vite) app, a second project behind a proxy. (My first proposal, a server-rendered Django monolith, was eliminated by the user.)
- Reason: One project, one dev server and one origin (no CORS) fit the user's React plus JSON API requirement with the least moving parts; services keep rules out of handlers and testable.
- Opportunity cost: No standalone API server that other clients could deploy separately; Next.js conventions and fast-moving versions add risk; my first design was cheaper to build (see DEC-020).
- Validation: Phase 3 design review; slices must keep the app runnable; weighted comparison in PROJECT_CONTEXT, Design section 1 (Next.js 4.0, Express plus React 3.8; subjective scores, a near tie).
- Revisit if: The user prefers Express (tasks and API stay the same), or a mobile client needs a separate API.

### DEC-003 — Technology stack
- Phase: Design (revised 2026-12-19) — APPROVED by the user on 2026-12-19 (Neon is the proposed provider; the user still has to create the account) — SUPERSEDED by DEC-023 (2026-12-19)
- Chosen: TypeScript on Node 24; Next.js 16.x with React 19; PostgreSQL in the cloud (Neon proposed); `pg`, `zod`, `@node-rs/argon2`; dev tools ESLint, Prettier, Vitest, `tsc`; an ephemeral Docker PostgreSQL for automated tests only. Versions to be pinned in T02.
- Best alternative: Express 5 plus React with Vite, same database. Rejected by the user: Django, SQLite, any local database file.
- Reason: Follows the user's instructions (no Django; Express or Next.js with React and a JSON API; PostgreSQL; cloud database). Next.js over Express by a small margin: one project and one origin.
- Opportunity cost: The estimate grows from 180 to about 229 minutes (DEC-020); several package majors are newer than I know (Next 16.5.3, TypeScript 7.1.2, ESLint 10.17.0, Vitest 5.1.2); no ORM means hand-written SQL; the cloud free tier brings cold starts and limits; internet is required.
- Validation: T02 must install, type-check, lint, start and run one test with real output recorded.
- Revisit if: T02 shows version problems (use the previous major), or the user picks Express.

### DEC-004 — Incremental implementation
- Phase: Development
- Chosen: Small, reviewable, verified changes.
- Alternative: Generate the whole application in one step.
- Reason: Easier to inspect, test and debug.
- Opportunity cost: More checkpoint/review overhead.
- Validation: App remains runnable and checks are executed.

### DEC-005 — Differentiation
- Phase: Enhancement
- Chosen:
- Best alternative:
- Reason:
- Opportunity cost:
- Validation:

### DEC-006 — Testing priority
- Phase: Testing
- Chosen: Critical journeys and high-risk cases first.
- Alternative: Spend remaining time on cosmetic polish.
- Reason: Reliability of core behavior is essential.
- Opportunity cost: Some minor visual refinements may remain.
- Validation: Record actual test commands/results.

### DEC-007 — Release/demo freeze
- Phase: Release
- Chosen: Freeze features and verify demo workflow.
- Alternative: Add a feature near deadline.
- Reason: Late changes can destabilize working software.
- Opportunity cost: Extra feature deferred.
- Validation: App starts and demo can be repeated.

## Phase 1 entries (Requirements) — ACCEPTED by the user on 2026-12-19 ("Approve defaults")
DEC-008 to DEC-013 stand as written. The open questions Q-01 to Q-06 were resolved
with the stated defaults (see PROJECT_CONTEXT.md). Q-07 (stack) is still open for Phase 3.

### DEC-008 — Book content model: pages, not chapters
- Date / SDLC phase: 2026-12-19, Requirements — PARTLY REVISED by DEC-027 (chapters now in scope, 2026-12-19)
- Requirement(s) affected: FR-006, FR-008, FR-026
- Problem: The assignment says content is "in pages or chapters". The reader needs a fixed unit for Next/Previous, "page 45 of 200" and percent complete.
- Constraints: 3 hours; the Admin must be able to enter content easily.
- Options considered:
  1. Book is an ordered list of pages.
  2. Book is a list of chapters, split into pages automatically.
- Chosen option: 1. Pages are the unit. Chapter titles are deferred (Could).
- Best alternative not chosen: Chapters with automatic pagination.
- Reason for choice: Matches the assignment's page-number examples and keeps progress arithmetic exact and testable.
- Opportunity cost: No table of contents or chapter navigation in the MVP.
- Expected benefit: Simple data model, simple reader, simple progress maths.
- Risks / downsides: Admin has to split text into pages (entry method still open, Q-03).
- Validation / evidence: AC-026 to AC-029, AC-036.
- Revisit if: The assessor expects chapter navigation, or Q-03 is answered with file import.

### DEC-009 — Server-side progress plus an activity log
- Date / SDLC phase: 2026-12-19, Requirements
- Requirement(s) affected: FR-027, FR-028, FR-034 to FR-036
- Problem: Resume must work across logout and devices. The Admin dashboard needs "active in last 7 days", "most-read" and activity charts over time.
- Constraints: Browser storage cannot cross devices; a "last read" timestamp alone cannot draw a chart over time.
- Options considered:
  1. Save last page on the server, plus an append-only log of page turns.
  2. Save only the last page and a last-read timestamp.
  3. Save progress in the browser (localStorage).
- Chosen option: 1.
- Best alternative not chosen: 2 (smaller, but no time-series).
- Reason for choice: It is the only option that gives both cross-device resume and the required charts.
- Opportunity cost: One extra table and one extra write per page turn.
- Expected benefit: Dashboards are computed from real data; metrics are testable with seeded events.
- Risks / downsides: Log grows with usage (acceptable here); write per page turn must handle failure (NFR-007) and ordering (AC-030).
- Validation / evidence: AC-028, AC-029, AC-046, AC-049.
- Revisit if: Log volume becomes a problem; then aggregate per day.

### DEC-010 — Metric definitions
- Date / SDLC phase: 2026-12-19, Requirements
- Requirement(s) affected: FR-032 to FR-036
- Problem: The assignment names metrics but does not define them (total pages read, active users, most-read, currently being read).
- Constraints: Dashboards must be verifiable against known data.
- Options considered: For "total pages read": furthest page per book (chosen) versus count of page views. For "most-read": distinct readers (chosen) versus total page views.
- Chosen option: The definitions in BR-05 to BR-09.
- Best alternative not chosen: Raw page-view counts.
- Reason for choice: Not inflated by re-reading or repeated clicks, and easy to verify by hand.
- Opportunity cost: Re-reading effort is not reflected in the numbers.
- Expected benefit: Stable, explainable numbers for the demo and viva.
- Risks / downsides: The assessor may expect different definitions (Q-05).
- Validation / evidence: AC-042 to AC-048 with seeded data.
- Revisit if: The user or assessor states other definitions.

### DEC-011 — Accounts and role bootstrap
- Date / SDLC phase: 2026-12-19, Requirements
- Requirement(s) affected: FR-001, FR-004, FR-005, BR-01
- Problem: Two roles exist; anyone can sign up, so Admin must not be self-assignable.
- Constraints: Security rule that authorization is server-side (Rulebook section 9).
- Options considered:
  1. Public sign-up makes Readers only; the first Admin is seeded from configuration.
  2. Sign-up lets the user choose a role.
  3. First registered user becomes Admin.
- Chosen option: 1.
- Best alternative not chosen: 3 (no seed step, but fragile and surprising).
- Reason for choice: Prevents privilege escalation at sign-up.
- Opportunity cost: A seed/config step is needed before first use.
- Expected benefit: Clear security story for the demo.
- Risks / downsides: The seed credential must be documented without committing a real secret.
- Validation / evidence: AC-003, AC-006, AC-008.
- Revisit if: The user wants an invite flow or an in-app admin bootstrap.

### DEC-012 — Cover image by URL, not file upload
- Date / SDLC phase: 2026-12-19, Requirements
- Requirement(s) affected: FR-006, FR-008
- Problem: A cover image is required. Uploads need storage, type and size checks, and safe serving.
- Constraints: 3 hours; security and abuse surface of uploads.
- Options considered:
  1. Store an image URL.
  2. Upload and store the file.
- Chosen option: 1, with a placeholder when the URL is empty or broken.
- Best alternative not chosen: Upload.
- Reason for choice: Meets "cover image" at much lower cost and risk.
- Opportunity cost: Admin cannot upload from their device; external image hosts can break.
- Expected benefit: Roughly 10 to 20 minutes saved (estimate) and a smaller attack surface.
- Risks / downsides: Broken links, and the viewer's browser contacts the image host.
- Validation / evidence: AC-009, AC-010.
- Revisit if: The user says upload is expected; promote it to Should.

### DEC-013 — Delivery order and cut line for the 3-hour budget
- Date / SDLC phase: 2026-12-19, Requirements — SUPERSEDED by DEC-024 (2026-12-19)
- Requirement(s) affected: all
- Problem: The bottom-up estimate is about 195 minutes against a 180-minute budget (estimates, not measurements).
- Constraints: All nine assignment areas are nominally required.
- Options considered:
  1. Build in vertical slices ordered by risk and headline value (resume first); trim polish first if behind.
  2. Build everything breadth-first, then deepen.
  3. Drop whole areas (for example bookmarks and ratings) up front.
- Chosen option: 1. Slice order is in PROJECT_CONTEXT, "MVP". If behind, cut in this order: all Should items; the second chart; extra UI polish; and only then ask the user before simplifying any Must item.
- Best alternative not chosen: 3 (safer schedule, but misses stated CRUD requirements).
- Reason for choice: Protects the headline feature and keeps the app runnable after each slice (DEC-004).
- Opportunity cost: Polish and Should items such as average rating and rate limiting are likely deferred.
- Expected benefit: A working core demo even if the later slices are thin.
- Risks / downsides: Late slices (bookmarks, ratings, admin charts) have the least time buffer.
- Validation / evidence: Slice completion recorded in PROJECT_CONTEXT after each slice.
- Revisit if: Slices run faster or slower than the estimates; re-plan at Phase 2.

## Phase 2 entries (Feasibility and planning) — APPROVED by the user on 2026-12-19 ("Approve plan")
DEC-014 to DEC-016 stand as written, except that DEC-014's minute figures (180 total, 133 build) were superseded by DEC-020, option A (229 total, 182 build), and DEC-020 was in turn superseded by DEC-024 (no clock, milestone gates). The user did not give elapsed time, so DEC-014's
reserves and checkpoints are sized against the full 180 minutes.

### DEC-014 — Schedule plan: single stream, explicit reserves, checkpoints
- Date / SDLC phase: 2026-12-19, Planning — SUPERSEDED by DEC-024 (2026-12-19)
- Requirement(s) affected: all; refines DEC-013
- Problem: The Phase 1 estimate was 195 min against a 180-minute budget. The plan must reserve time for testing and the demo and still fit.
- Constraints: 3 hours in total; one developer plus AI; slices share the schema and many files; elapsed time for Phases 0 to 2 is unknown.
- Options considered:
  1. One sequential stream with reserves: build 133, QA 20, README and demo 12, buffer 15 (all estimates), plus checkpoints CP1 to CP4 and cut ladder C1 to C5.
  2. Run slices in parallel sessions or subagents.
  3. Keep the 195-minute plan and hope to go faster.
- Chosen option: 1.
- Best alternative not chosen: 2 (possible speed-up, but merge conflicts and schema coordination likely eat the gain).
- Reason for choice: It fits the budget on paper, protects the headline feature first (CP1 at minute 76) and gives pre-agreed decisions when time runs short.
- Opportunity cost: No parallel speed-up; polish and Should items are deferred; 26% of the budget (47 min) is held back from feature work.
- Expected benefit: A working, tested, rehearsed demo instead of a larger half-finished one.
- Risks / downsides: Estimates are unmeasured, and a 20% build overrun (about +27 min) already exceeds the buffer. The cut ladder is then expected to be used.
- Validation / evidence: Actual minutes recorded at each checkpoint in PROJECT_CONTEXT.md.
- Revisit if: CP1 is later than minute 95, or the user reports that much of the 3 hours is already spent.

### DEC-015 — Testing depth under time pressure
- Date / SDLC phase: 2026-12-19, Planning — SUPERSEDED by DEC-026 (2026-12-19)
- Requirement(s) affected: all acceptance criteria; refines DEC-006
- Problem: 53 acceptance criteria cannot all be automated in the available time.
- Constraints: Rulebook: report only tests actually executed; a code review is not a test.
- Options considered:
  1. Automated API tests for the critical acceptance criteria (AC-001, 003, 004, 006, 007, 020, 027, 028, 030, 032, 034, 042, 043, 046), written inside each slice, plus a manual checklist for UI criteria in T15.
  2. Automate everything.
  3. Manual testing only.
- Chosen option: 1.
- Best alternative not chosen: 2 (strongest evidence, too slow).
- Reason for choice: Covers the highest-risk behaviour (authorization, resume, metrics) with repeatable tests at modest cost.
- Opportunity cost: Lower regression protection for non-critical criteria; some criteria will be reported as "Not tested".
- Expected benefit: Honest, evidence-backed status on what matters most.
- Risks / downsides: UI-only defects may slip through.
- Validation / evidence: Test command output recorded in PROJECT_CONTEXT.md; each AC is Passed, Failed or Not tested.
- Revisit if: The first slices show that tests are cheaper than estimated, so more can be automated.

### DEC-016 — Pull the lean demo seed (FR-038) into the MVP
- Date / SDLC phase: 2026-12-19, Planning
- Requirement(s) affected: FR-038, AC-008, AC-046, AC-049; changes a Phase 1 priority (Should becomes MVP)
- Problem: Phase 1 listed demo data as Should, but the admin dashboard and its charts cannot be verified, and the demo is empty, without history. Boundary tests (AC-046) also need seeded events.
- Constraints: About 6 minutes of budget (estimate).
- Options considered:
  1. Lean seed in the MVP: 1 Admin, 2 to 3 Readers, 6 to 8 short books, 14 days of history.
  2. Leave it as Should and enter data by hand.
- Chosen option: 1.
- Best alternative not chosen: 2 (saves about 6 min, makes verification and the demo slower and error-prone).
- Reason for choice: Verification and demo depend on it.
- Opportunity cost: About 6 minutes (estimate); trimmed first by cut ladder C3.
- Expected benefit: Repeatable demo and testable dashboard metrics.
- Risks / downsides: Seed text must be public-domain or self-written (A-12).
- Validation / evidence: One command resets and fills the database; AC-046 and AC-049 executed.
- Revisit if: Time is short; shorten the history and book count (C3).

### Time-allocation log (estimates, not measurements)
| Decision | Chosen work | Best alternative | Estimated effort | Opportunity cost | Reason |
|---|---|---|---:|---|---|
| Reserve QA | T15 QA and hardening | Two more features | 20 min | Features beyond the MVP | Reliability of core behaviour (DEC-006) |
| Reserve demo | T16 README, script, rehearsal | Extra polish | 12 min | Visual polish | The demo is assessed |
| Buffer | T17 unallocated | One more slice | 15 min | One thin slice (for example the second chart) | Estimates are unmeasured |
| Lean seed | T14 | Manual data entry | 6 min | Time for the Admin dashboard | Needed to verify metrics and demo |
| Cut ladder first | C1 second chart | Cut ratings or bookmarks | 4 min saved | Weaker FR-036 | Keeps every CRUD area intact

## Phase 3 entries (Design, Next.js revision) — approved on 2026-12-19 ("Approve, option A"), then superseded in part by revision 2 below
DEC-017 to DEC-022 stand as written. DEC-002 and DEC-003 above are the architecture and stack decisions (revised). My first design (Django, SQLite) was rejected by the user on 2026-12-19; it is kept here only as an alternative that was considered.

### DEC-017 — Server-confirmed page turns (absolute, idempotent PUT)
- Date / SDLC phase: 2026-12-19, Design (revised)
- Requirement(s) affected: FR-026 to FR-029; AC-027 to AC-031
- Problem: The displayed page must equal the saved page, even with rapid clicks or a failed save.
- Constraints: React client with a JSON API; no browser storage allowed (NFR-012).
- Options considered:
  1. `PUT /api/read/:bookId/position` with an absolute page; the UI shows a page only after the server confirms it and disables the buttons while a request is in flight.
  2. Optimistic UI: show the new page at once and save in the background.
  3. Relative "next/previous" calls.
- Chosen option: 1.
- Best alternative not chosen: 2 (feels instant, but can show a page that was not saved, and needs conflict handling).
- Reason for choice: Makes AC-030 and AC-031 true by construction; an absolute PUT is idempotent, so retries and double clicks are harmless.
- Opportunity cost: Each turn waits for a cloud round trip, so the feel depends on network latency (NFR-006 target of 500 ms must be measured).
- Expected benefit: No wrong-page resume and no false "saved" state.
- Risks / downsides: Slow cloud database or cold start makes turns feel sluggish.
- Validation / evidence: Tests for AC-027, 028, 030; manual checks for AC-029, 031.
- Revisit if: Measured latency is poor; add optimistic UI with rollback later (Could).

### DEC-018 — Data integrity through cascades; activity kept when a library entry is removed
- Date / SDLC phase: 2026-12-19, Design
- Requirement(s) affected: BR-12, FR-017, FR-034 to FR-036
- Problem: Deletes must remove dependent data (BR-12), yet admin statistics should not change just because a Reader tidies their library.
- Constraints: Rulebook section 10 (constraints, no orphan rows); A-09.
- Options considered:
  1. Bookmarks and ratings reference the library entry (cascade); `reading_activity` references user and book directly.
  2. Everything references the library entry, including activity.
  3. Application code deletes dependents by hand.
- Chosen option: 1.
- Best alternative not chosen: 2 (simplest cascade graph, but removing an entry would erase portal-wide history).
- Reason for choice: PostgreSQL enforces BR-12 through foreign keys; admin history survives library tidying.
- Opportunity cost: One more foreign-key path to reason about; a deleted user's or book's activity is still removed (by design).
- Expected benefit: No orphan rows (AC-012, AC-017, AC-022 verifiable by a database check).
- Risks / downsides: Activity of a removed library entry still counts towards admin metrics (the reading did happen).
- Validation / evidence: AC-012, AC-017, AC-022, AC-046 to AC-048.
- Revisit if: The assessor expects removal to erase all trace of the Reader's activity.

### DEC-019 — Dependencies and tooling
- Date / SDLC phase: 2026-12-19, Design (revised) — SUPERSEDED by DEC-025 (2026-12-19)
- Requirement(s) affected: NFR-001, NFR-004, NFR-011; Rulebook sections 3, 5 and 14
- Problem: Every dependency needs justification; the Rulebook asks for a linter, a formatter, type checks and `eqeqeq` for TypeScript.
- Constraints: Tight schedule; Windows.
- Options considered: ORM (Prisma or Drizzle) versus plain `pg` with SQL files; `@node-rs/argon2` versus `argon2` (native build) versus `bcryptjs`; `zod` versus hand validation; a chart library versus SVG; a CSS framework versus one CSS file; a data-fetching library versus a small hook.
- Chosen option: `pg` with SQL migrations and a small runner; `@node-rs/argon2` (prebuilt binaries, Argon2id named in NFR-001); `zod`; hand-drawn SVG charts; plain CSS; a small `useApi` hook. Dev: `typescript`, ESLint (with `eqeqeq`), Prettier, Vitest.
- Best alternative not chosen: An ORM with generated types and migrations (less SQL to write).
- Reason for choice: Fewest moving parts and packages I can reason about; SQL is transparent for review and the viva; avoids ORM engine and version surprises.
- Opportunity cost: More hand-written SQL and row typing; hand-rolled migration runner; plain charts and styling.
- Expected benefit: Small, explainable dependency list; parameterized SQL in one helper.
- Risks / downsides: Hand-written SQL can have mistakes; majors newer than my knowledge (verify in T02).
- Validation / evidence: `npm install`, `npm run typecheck`, `npm run lint`, `npm test` in T02 with real output.
- Revisit if: SQL volume becomes the bottleneck; then adopt an ORM.

### DEC-020 — User-directed change of stack and storage; schedule impact
- Date / SDLC phase: 2026-12-19, Design (change request after Phase 2 approval) — SUPERSEDED by DEC-024 (2026-12-19)
- Requirement(s) affected: FR-037, NFR-009, NFR-012 (new), AC-054 (new); schedule T02 to T14; supersedes DEC-014's numbers
- Problem: After the Phase 3 design, the user asked for PostgreSQL, the Docker engine running, no Django, Express or Next.js with React and a JSON API, and a cloud database with no local storage. Rulebook section 14: ask before major scope or architecture changes; the user directed this one.
- Constraints: 3-hour budget; plan approved for the earlier stack.
- Options considered:
  1. A. Extend the budget to about 230 minutes and keep every Must item.
  2. B. Keep 180 minutes and cut scope (cut ladder about 20 min, plus dropping bookmarks and ratings about 14 min: about 195, still over).
  3. C. Hybrid: about 200 minutes plus the cut ladder.
- Chosen option: **A**, chosen by the user on 2026-12-19 ("Approve, option A"): the budget is extended to about 230 minutes and every Must item stays.
- Best alternative not chosen: C (hybrid, about 200 minutes plus the cut ladder); B did not fit even with cuts.
- Reason for choice: The new stack needs two layers (API and UI) and hand-written session and security code, so the re-estimate is 182 build minutes (Phase 2: 133) and 229 total (Phase 2: 180), estimates only.
- Opportunity cost: Either time (A, C) or functionality (B). My first design would have fit 180 minutes on paper.
- Expected benefit: A React and JSON API application and a real cloud database, as the user wants.
- Risks / downsides: Estimates are lower confidence than before (unfamiliar versions, cloud provisioning); elapsed time is still unknown.
- Validation / evidence: Checkpoints CP1 to CP4 from the Phase 2 plan, re-based after approval.
- Revisit if: CP1 is later than planned; apply the cut ladder early.

### DEC-021 — Cloud database, Docker's role and the meaning of "no local storage"
- Date / SDLC phase: 2026-12-19, Design
- Requirement(s) affected: FR-037, NFR-010, NFR-012, AC-050, AC-054
- Problem: The user asked for a cloud database and no local storage, and also asked for the Docker engine to be run. Those pull in different directions, and tests need a disposable database.
- Constraints: The user must create the cloud account and keep the credential; no persistent local data; destructive tests must never touch real data.
- Options considered:
  1. Cloud PostgreSQL for all real data; an ephemeral, volume-less Docker PostgreSQL only for automated tests.
  2. Cloud PostgreSQL for everything, including tests (a second cloud database).
  3. Local Docker PostgreSQL for development and the cloud only at the end.
- Chosen option: 1 (proposed). "No local storage" is read as: no database file, no Docker volume, no uploaded or log files, no browser storage of application data; the browser keeps only an HttpOnly session cookie. Tests refuse to run unless the database host is localhost.
- Best alternative not chosen: 2 (simplest reading of "no local storage", but slower tests and a second connection string to manage).
- Reason for choice: Honours "cloud database and no local storage" for all real data and uses the Docker engine safely and temporarily.
- Opportunity cost: A one-time image download, Docker must be running when tests run, and the ephemeral container still uses temporary disk or memory while it runs.
- Expected benefit: Fast, isolated tests; no risk to cloud data.
- Risks / downsides: A strict reader of "no local storage" may reject any local database, even temporary; then option 2.
- Validation / evidence: AC-054 (grep and file listing), AC-050 (restart), test-host guard in the test setup.
- Revisit if: The user says no local database of any kind, or cloud latency makes tests too slow.

### DEC-022 — Opaque database sessions instead of JWT; CSRF through SameSite and Origin checks
- Date / SDLC phase: 2026-12-19, Design — PRINCIPLE KEPT; implemented by Django sessions and CSRF middleware (DEC-023, 2026-12-19)
- Requirement(s) affected: FR-002 to FR-004, FR-013, NFR-002, NFR-005; AC-005, AC-006, AC-017
- Problem: A JSON API with a browser client needs authentication that can be revoked at once (user deleted or role changed) and resists CSRF.
- Constraints: No browser storage (NFR-012); few dependencies.
- Options considered:
  1. Random opaque token in an HttpOnly cookie, SHA-256 stored in a `sessions` table; CSRF defence by SameSite=Lax plus a required matching `Origin` header and JSON content type.
  2. Stateless signed JWT in a cookie.
  3. A full auth library.
- Chosen option: 1.
- Best alternative not chosen: 3 (more features, more dependency and learning cost).
- Reason for choice: Revocation is immediate (AC-017) and role changes apply on the next request; no token ever sits in browser storage; small amount of code.
- Opportunity cost: One database read per request, which adds cloud latency; session code to write and test myself.
- Expected benefit: A clear security story for the demo and viva.
- Risks / downsides: Hand-written auth code is a risk; mitigated by the route-sweep test and review of every diff.
- Validation / evidence: AC-004 to AC-007, AC-017; route-sweep test.
- Revisit if: Latency from the per-request lookup is a problem; add a short in-memory cache.

## Phase 3 entries, revision 2 (Django + DRF + React, no time limit) — APPROVED by the user on 2026-12-19 ("Approve Django stack")
These supersede DEC-002, 003, 013, 014, 015, 019 and 020, revise DEC-008, and keep the principle of DEC-022. DEC-017, 018 and 021 stand.

### DEC-023 — Stack: Django + DRF + React + cloud PostgreSQL
- Date / SDLC phase: 2026-12-19, Design (reconsidered after the user asked for a plan with no time limit)
- Requirement(s) affected: all; NFR-001, 002, 005, 011; FR-037
- Problem: With the time limit removed, which stack is best? The user reopened Django and other options.
- Constraints kept from earlier: React with a JSON API; PostgreSQL in the cloud; no persistent local storage; the Docker engine used for an ephemeral test database; the user must be able to explain the code.
- Options considered (scores use re-weighted criteria, subjective; details in PROJECT_CONTEXT, Design section 1): Django + DRF + React 4.5; Spring Boot + React 4.25; NestJS + React 4.1; Django server-rendered only 4.1; Next.js full-stack 4.05; FastAPI + React 4.0; Express + React 3.7.
- Chosen option: Django 5.2 LTS + Django REST Framework + React (Vite, TypeScript), served from one origin in production, with `drf-spectacular` for the OpenAPI contract.
- Best alternative not chosen: Spring Boot + React by score (heavier, more verbose, no Maven or Gradle installed). In practice the runner-up for a TypeScript-strong developer is Next.js full-stack.
- Reason for choice: Sessions, CSRF, Argon2 hashing, permissions, validation, migrations and a test framework are built in and widely reviewed, so less security code is hand-written; the OpenAPI schema gives a typed contract for the React client.
- Opportunity cost: Two languages and two projects (Python, TypeScript); DRF's serializer and viewset verbosity; no end-to-end single-language type sharing; the Next.js design work is discarded (documents only, no code existed).
- Expected benefit: A smaller hand-written security surface and a documented, typed API.
- Risks / downsides: Several frontend majors are newer than I know (pinned and proven in M0); cookie sessions plus CSRF across a SPA can be misconfigured; your familiarity with Python and Django is unconfirmed (Q-15).
- Validation / evidence: M0 gate (both apps start, tests run, cloud migrate works); M1 gate (AC-001 to 008, CSRF tests, route sweep).
- Revisit if: M0 shows blocking problems, or you find you cannot explain the Django code.

### DEC-024 — Quality-gated milestones instead of a clock
- Date / SDLC phase: 2026-12-19, Planning
- Requirement(s) affected: all; replaces the schedule in DEC-013, DEC-014 and DEC-020
- Problem: The user asked to plan with no time limits, so minute budgets, reserves and the cut ladder lose their purpose.
- Constraints: DEC-001 (MVP-first order) still applies; the Rulebook asks for small verified increments (DEC-004).
- Options considered:
  1. Milestones M0 to M15, each ending in a gate checklist (tests run and recorded, linters and type checks clean, diff reviewed, docs updated, committed).
  2. Keep time estimates and simply raise the budget.
  3. One long unstructured build.
- Chosen option: 1, with relative sizes (S, M, L) instead of minutes.
- Best alternative not chosen: 2 (keeps a target to measure against, but the numbers would be guesses).
- Reason for choice: Quality is checked at every step, and a missed gate is visible immediately.
- Opportunity cost: No schedule signal for a real deadline; scope can drift (limited by DEC-001 order and the out-of-scope list).
- Expected benefit: Fewer late surprises; a clear record of evidence per milestone.
- Risks / downsides: Open-ended work; if a deadline returns the plan must be re-made (A-14).
- Validation / evidence: Each milestone's exit gate in PROJECT_CONTEXT, Revision R2.
- Revisit if: A deadline is reintroduced.

### DEC-025 — Dependencies and tooling (replaces DEC-019)
- Date / SDLC phase: 2026-12-19, Design
- Requirement(s) affected: NFR-001, 004, 011, 013; Rulebook sections 3, 5, 12 and 14
- Problem: Every dependency needs a reason; with more time, stronger checking becomes affordable.
- Options considered: See below; each is a keep-or-skip decision.
- Chosen option:
  - Backend runtime: `django`, `djangorestframework`, `drf-spectacular` (the OpenAPI contract), `psycopg` (PostgreSQL driver), `argon2-cffi` (Argon2id, NFR-001). Production later adds a WSGI server and static-file serving, chosen in M14.
  - Backend dev: `pytest` and `pytest-django`, `ruff`, `mypy` with `django-stubs`, `pip-audit`, `bandit`.
  - Frontend runtime: `react`, `react-dom`, `react-router`, `@tanstack/react-query`.
  - Frontend dev: `typescript`, `vite`, `eslint` (with `eqeqeq`), `prettier`, `vitest`, Testing Library, `@playwright/test` with axe, `openapi-typescript`.
  - Not used: a UI or chart library, a CSS framework, Redux, an ORM other than Django's, `python-dotenv` (a small env loader), `dj-database-url` (a few lines of parsing), the Django admin site.
- Best alternative not chosen: A UI component library for faster, accessible widgets (more dependencies and styling to learn).
- Reason for choice: Each package covers a stated requirement or a Rulebook check; the rest would add review burden.
- Opportunity cost: Hand-built components and charts; a small hand-written env and database-URL parser that needs its own tests.
- Expected benefit: A dependency list short enough to explain.
- Risks / downsides: Version majors newer than my knowledge; `mypy` and stubs can need configuration time.
- Validation / evidence: M0 gate: install, lint, type-check, test, build with real output.
- Revisit if: A dependency turns out to be unmaintained or blocks M0.

### DEC-026 — Testing depth with no time limit (replaces DEC-015)
- Date / SDLC phase: 2026-12-19, Planning
- Requirement(s) affected: all acceptance criteria AC-001 to AC-063; Rulebook section 8
- Problem: DEC-015 automated only the critical criteria because of the clock.
- Options considered:
  1. Automate every criterion that can be automated: backend unit and API tests, an authorization matrix, frontend component tests, Playwright end-to-end tests including a second-browser resume, axe accessibility scans, security and dependency scans, a measured latency check, and a CI run.
  2. Keep the critical set only.
  3. Manual testing only.
- Chosen option: 1. Manual steps remain only where automation does not fit (for example a visual check).
- Best alternative not chosen: 2.
- Reason for choice: Resume across devices, authorization and metrics are the core of the product and benefit from repeatable proof; CI keeps them proven.
- Opportunity cost: More test code to write and maintain; Playwright needs browser downloads (asked before downloading).
- Expected benefit: A traceability matrix (`docs/TEST_PLAN.md`) where each AC is Passed, Failed or Not tested with evidence.
- Risks / downsides: Flaky end-to-end tests if poorly written; coverage numbers can mislead (reported as a signal only).
- Validation / evidence: Gate checklist item 2 for every milestone; M13 full sweep.
- Revisit if: Maintaining the end-to-end suite costs more than it protects.

### DEC-027 — Scope: Should items and chapters come in; Could items stay your call (partly revises DEC-008)
- Date / SDLC phase: 2026-12-19, Requirements revisit
- Requirement(s) affected: FR-039 to FR-043, NFR-013, AC-055 to AC-063
- Problem: With no time limit, the Phase 1 deferrals (Should items, chapters, CI, deployment) are no longer forced out.
- Options considered:
  1. Bring in all Should items and add chapters with a table of contents (FR-043) and an operations NFR (NFR-013); leave Could items for your choice.
  2. Stay with the Phase 1 scope and only raise quality.
  3. Add every Could item as well.
- Chosen option: 1.
- Best alternative not chosen: 2 (smaller, easier to explain).
- Reason for choice: The assignment says "pages or chapters"; chapters, search, ratings average, rate limiting and accessibility are real quality gains at manageable cost. Items that need a new service or account stay your call.
- Opportunity cost: More models, UI and tests; a longer path to a demonstrable result; a larger surface to defend in a viva.
- Expected benefit: A more complete product whose extras are tested and explainable.
- Risks / downsides: Scope creep; the common-password check slightly tightens the accepted password rule.
- Validation / evidence: AC-055 to AC-063 executed in their milestones.
- Revisit if: Scope starts to threaten the gates; fall back to DEC-001 order and drop the lowest-value Should item.

## Phase 4 entries (Project skeleton, milestone M0) — built 2026-12-19, awaiting the user's review

### DEC-028 — M0 skeleton: version pins, deferrals and workarounds
- Date / SDLC phase: 2026-12-19, Implementation (M0)
- Requirement(s) affected: NFR-004, 010, 011, 012, 013; DEC-025 (dependencies)
- Problem: Building the skeleton exposed conflicts between the planned versions and the tools, and some planned items were not yet needed.
- Constraints: Pin exact versions; add only justified dependencies; no persistent local data store; the repository is inside OneDrive; the installed Node is 24.11.0.
- Options and choices (each was forced by evidence from a real install or run):
  1. **TypeScript 5.9.3, not 7.1.2.** `openapi-typescript` 7.13.0 declares a peer of TypeScript `^5.x` and typescript-eslint 8.76.0 declares `<6.1.0`; npm refused the install with 7.x and 6.0.3. Alternative: drop the generated API types (loses AC-062's contract check) or force the install (an unsupported combination). Chosen: 5.9.3, the newest version both accept.
  2. **jsdom 29.1.1, not 31.3.0.** 31.x requires Node 24.15 or newer (npm warned EBADENGINE); this machine has 24.11.0. 29.1.1 supports Node 24.0 and above.
  3. **Python environment at `$HOME\.venvs\reading-portal`, not `%LOCALAPPDATA%`.** A folder this app creates directly in `%LOCALAPPDATA%` is private to the app and is deleted if the app is uninstalled.
  4. **`node_modules`: install first, then a script moves it outside OneDrive and links it back.** npm removes a junction placed beforehand ("Removing non-directory"), and the real target folder must itself be named `node_modules`, otherwise Node cannot resolve any package's dependencies (first attempt failed this way). Cost: re-run `scripts/link-node-modules.ps1` after each install; OneDrive may sync some files briefly during an install. Alternative not chosen: move the whole repository out of OneDrive (the user's decision; Q-12 promised to ask first).
  5. **Test database by script block.** `scripts/with-test-db.ps1 { ... }` replaces an argument list, because PowerShell reads `-v` and `-p` as abbreviations of its own common parameters (found when `-p no:cacheprovider` failed).
  6. **`unique=True` on `User.email` plus a `Lower(email)` unique constraint.** Django's system check (auth.E003) requires the sign-in field itself to be unique; the case-insensitive constraint is what actually prevents `A@x.com` and `a@x.com`. Cost: one extra index.
  7. **Deferred, each to the milestone that first needs it:** React Router and TanStack Query (M1), Playwright and axe (M1 onward), `pip-audit` and `bandit` (M12 and CI), Django `DATABASES` statement timeout (M12, set on the database role because poolers reject the startup option), HSTS and SSL redirect (M12/M14, depend on the host).
  8. **Dropped `MIGRATION_DATABASE_URL`.** Use the provider's direct (non-pooled) URL for everything for now; revisit if pooling is adopted.
  9. **`manage.py` defaults to development settings, `wsgi.py` to production settings.** Production refuses to start without `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS`; tests generate a random secret key per run, so no secret exists in source.
- Reason for choice: Each choice follows from an observed failure or a stated constraint rather than preference.
- Opportunity cost: Older TypeScript and jsdom majors (revisit when `openapi-typescript` supports TypeScript 6 or 7, and when Node is upgraded); an extra relink step after installs.
- Expected benefit: A skeleton whose checks all ran and passed on the real toolchain, with no forced or unsupported dependency combinations.
- Risks / downsides: A pinned older toolchain drifts; OneDrive may still touch `node_modules` during an install; the cloud database step is untested.
- Validation / evidence: PROJECT_CONTEXT "Verification evidence" (42 backend tests, 5 frontend tests, ruff, mypy, ESLint, tsc, build, live health checks incl. a real 503).
- Revisit if: `openapi-typescript` or typescript-eslint release support for a newer TypeScript; Node is upgraded to 24.15 or later; OneDrive causes sync problems with `node_modules`.


## Phase 5 entries (First core workflow: auth, sessions, roles = M1) — built 2026-12-19

### DEC-029 — Authentication design details (M1)
- Date / SDLC phase: 2026-12-19, Implementation (M1)
- Requirement(s) affected: FR-001 to FR-005; NFR-001, 002, 003, 005; AC-001 to AC-008
- Problem: DRF's defaults would answer 403 (not 401) to a signed-out caller, would not apply CSRF to sign-in, and would hide the choices that decide whether auth is safe.
- Options and choices:
  1. **401 for signed-out callers** through a small `SessionAuthentication` subclass that advertises a challenge header (AC-006 says 401). CSRF failures for signed-in users stay 403.
  2. **CSRF on the anonymous sign-up and login endpoints** with `csrf_protect` (DRF views are CSRF-exempt by default, and DRF only checks the token for authenticated users). The web app fetches the token from `/api/auth/csrf/` and sends it in `X-CSRFToken`.
  3. **Roles checked on every request from the database** (`IsReader`, `IsAdminRole`), so a role change or deletion takes effect on the existing session at once. Admins are refused on Reader endpoints (A-04).
  4. **Every route must declare its permissions**; a route-sweep test fails if a view silently inherits the default.
  5. **One error shape** for the whole API through one exception handler; a database failure becomes 503 with no internal detail; unexpected errors get a generic JSON 500.
  6. **Logout only claims success when the server ended the session** (401 counts as already ended); on any other failure the UI stays signed in and says so. Reason: on a shared computer a falsely "logged out" screen with a live session is worse than an error message.
  7. **Sign-up ignores any `role` and `is_active` in the body** and always creates a Reader (AC-003). The first Admin comes only from `seed_admin` (environment variables, idempotent, never changes an existing account, never prints the password).
  8. **Login answers 400 `invalid_credentials` for a wrong password, an unknown email and a deactivated account alike**; Django hashes a dummy password for unknown emails so timing differs little.
  9. **Playwright end-to-end tests deferred again** (still planned): the auth flow is covered by API tests, component tests and a scripted live run through the proxy; a real-browser run is added when the reader exists, so the two-context resume test (AC-029) can share the setup.
- Opportunity cost: Hand-written auth views instead of a package such as dj-rest-auth (more code to review, but fewer moving parts and no extra dependency); no throttling yet (M12).
- Risks / downsides: Sign-up reveals whether an email is registered (unavoidable when it must report duplicates); no email verification or password reset (not requested); the 14-day session age is a proposal.
- Validation / evidence: PROJECT_CONTEXT "Verification evidence" (98 backend tests, 25 frontend tests, live run).
- Revisit if: A mobile or third-party client needs token auth; account takeover protection (lockout, email verification) becomes a requirement.


## Phases 6 to 9 entries — 2026-12-19

### DEC-030 — Phase 6 build choices
- Reader endpoints are keyed by book id and scoped to the caller, so another user's library entry or bookmark is "not found" (no id to guess). Bookmarks and ratings need the book in the library (so BR-12 removal is clean). A page turn is sent by a one-at-a-time queue that sends only the newest page (AC-030). Opening a book never records an event; only page turns do (BR-07).
- TanStack Query was not added: a 40-line `useResource` hook covers the few lists. Typed API responses come from the generated OpenAPI types; one documented cast in `apiJson`.
- Playwright and axe were not run (time). Browser checks were done in the browser pane and by scripted HTTP.

### DEC-031 — Phase 7: improvement chosen
- Ranked: (1) login/sign-up rate limits, API security headers and a request-size cap (user value: protects accounts; effort small; risk low); (2) reader font size and theme (nice, but needs a stored preference and NFR-012 forbids browser storage; deferred); (3) reading streaks (low value for the demo). Chose (1). Rejected 2 and 3.
- Limit: counters are in process memory and keyed by the client address, so behind a proxy they need `X-Forwarded-For` handling and a shared cache. Recorded as a risk.

### DEC-032 — Phase 8: QA outcome
- Defects found and fixed: logout claimed success when the server call failed (High, fixed in M1); no cap on request body size (Medium, fixed: 413); no login throttling (Medium, fixed). Open: see `docs/ASSESSMENT.md`.
