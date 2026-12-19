# AI Agent Practical Assessment — Phase Prompts

Use ONE prompt per iteration. Review the agent's output before giving the next prompt.
Replace [PROBLEM STATEMENT] with the actual assessment statement.

## Phase 0 — Inspect repository
```text
Act as my senior software engineer. Read ./code/ENGINEERING_RULEBOOK.md,
./code/PROJECT_CONTEXT.md and ./code/DECISION_LOG.md. Inspect the repository,
existing files, Git status, runtime, package scripts and available tools before
changing anything. Do not overwrite working code. Report the current state and
blockers. Do not implement yet.
```

## Phase 1 — Requirements elicitation and analysis
```text
Problem statement:
[PROBLEM STATEMENT]

Do not code yet. Analyze the problem and produce:
1. Problem summary, users and goals.
2. Functional requirements (FR-001...) and non-functional requirements (NFR-001...).
3. Inputs, outputs, business rules, system boundaries and user journeys.
4. Testable acceptance criteria (AC-001...).
5. Edge cases, failure scenarios and validation rules.
6. Assumptions, ambiguities, dependencies and risks.
7. Priorities: Must / Should / Could / Out of scope.
8. A realistic MVP for the available time.
Do not silently invent requirements. Update code/PROJECT_CONTEXT.md and record
important scope trade-offs in code/DECISION_LOG.md. Stop for my review.
```

## Phase 2 — Feasibility and planning
```text
Using accepted requirements, assess technical, operational and schedule
feasibility. Break the work into small tasks with dependencies, completion
criteria and realistic time estimates. Identify risks and mitigations. Define
the MVP, Definition of Done, and what will be deferred. Reserve time for testing
and demonstration. Update PROJECT_CONTEXT.md and DECISION_LOG.md. Do not code.
Stop for approval.
```

## Phase 3 — System analysis and design
```text
Design the simplest architecture that meets accepted requirements. Explain:
stack selection; components and responsibilities; data model/ERD if needed;
API contracts if needed; frontend routes/state; validation and security
boundaries; error handling; logging; test strategy; project structure.
Compare meaningful alternatives and trade-offs. Avoid unnecessary microservices,
dependencies and abstractions. Record decisions and opportunity costs. Update
PROJECT_CONTEXT.md. Do not implement until I approve the design.
```

## Phase 4 — Project setup and runnable skeleton
```text
Implement only the approved project skeleton. Follow existing conventions.
Add only justified dependencies, configuration, safe .env.example, formatter,
linter, type checks and basic test scripts where appropriate. Ensure secrets
are not committed. Add accurate README setup/run instructions. Run available
setup, lint, type-check, test and build commands. Report exact commands and
actual results. Keep the app runnable. Stop for review.
```

## Phase 5 — Implement first core workflow
```text
Implement the highest-priority end-to-end MVP workflow only. State requirement
IDs and files to be changed first. Work in small increments. Add validation,
safe error handling and relevant tests. Run checks and report actual results.
Do not add optional features or rewrite working code wholesale. Update project
context and decision log. Stop after this coherent slice for review.
```

## Phase 6 — Complete remaining MVP
```text
Implement the next highest-priority Must-have requirements in small vertical
slices. For each slice identify requirement IDs, expected behavior, affected
modules and tests. Keep the app runnable. Ensure frontend/backend/database
integration works where required. Run relevant checks after each slice. Do not
start optional features until all Must-have acceptance criteria are met.
Update project context and decision log. Stop for review.
```

## Phase 7 — Differentiation and UX
```text
Review the working MVP. Suggest no more than three improvements that directly
help users, can be completed and verified in the remaining time, and will not
destabilize the MVP. Rank by user value, effort, risk and opportunity cost.
Wait for approval. Implement one or two high-value improvements only, test them,
and log chosen and rejected alternatives.
```

## Phase 8 — QA, security and hardening
```text
Act as an independent QA engineer. Test acceptance criteria, happy paths,
missing/invalid/boundary inputs, duplicate submissions, authorization/data
isolation, API/dependency failures, persistence and responsive behavior where
applicable. Inspect logs, console, secrets, input handling and dependencies.
Classify defects Critical/High/Medium/Low. Fix Critical and High first, then
rerun relevant tests. Report exact tests run, actual results, fixes, untested
areas and remaining risks. Never fabricate test results or claim a full security
audit from a quick review.
```

## Phase 9 — Final review and demonstration
```text
Prepare the project for assessment. Verify documented startup, core demo flow,
configuration, no committed secrets, README accuracy, tests/build results and
demo data. Produce: project summary; architecture/data-flow explanation;
important decisions and trade-offs; 2-3 minute demo script; likely technical
questions with truthful answers; limitations and future improvements. Do not
add features unless fixing a critical defect. Update project context and log.
```

## Phase 10 — Viva rehearsal
```text
Act as a strict but fair assessor. Ask one question at a time about requirements,
architecture, data flow, APIs, database, technology choices, validation,
security, testing evidence, performance, limitations, trade-offs and AI-assisted
code. Wait for my answer, evaluate it, explain gaps and help me answer accurately.
Do not encourage claims about work or understanding I do not have.
```

## Emergency — Time is running out
```text
Stop optional work. Inspect the current state. Prioritize: app starts; primary
workflow works; required data/API behavior works; critical defects are fixed;
demo data and instructions are ready. Do not refactor broadly, change frameworks
or add features. Run only high-value checks possible in the remaining time.
Report unverified behavior honestly.
```
