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
- Phase: Design
- Chosen:
- Best alternative:
- Reason:
- Opportunity cost:
- Validation:

### DEC-003 — Technology stack
- Phase: Design
- Chosen:
- Best alternative:
- Reason:
- Opportunity cost:
- Validation:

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
- Date / SDLC phase: 2026-12-19, Requirements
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
- Date / SDLC phase: 2026-12-19, Requirements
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
DEC-014 to DEC-016 stand as written. The user did not give elapsed time, so DEC-014's
reserves and checkpoints are sized against the full 180 minutes.

### DEC-014 — Schedule plan: single stream, explicit reserves, checkpoints
- Date / SDLC phase: 2026-12-19, Planning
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
- Date / SDLC phase: 2026-12-19, Planning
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
