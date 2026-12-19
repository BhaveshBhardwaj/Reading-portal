# Engineering Rulebook — Industry-Level Software Practices

Apply these standards with judgment. Follow established language/framework
conventions. Do not overengineer or apply a rule mechanically.

## 1. Core principles
- Correctness, security, clarity and maintainability before cleverness.
- DRY: avoid duplicated knowledge and logic.
- KISS: prefer the simplest understandable solution.
- YAGNI: do not build speculative features.
- SOLID where it improves design; do not force patterns.
- Separation of concerns, high cohesion, low coupling.
- Least privilege, defense in depth, fail safely.
- Measure before optimizing.
- Treat AI-generated code as untrusted until reviewed and executed.

## 2. Naming and readability
- Use descriptive, intention-revealing names and consistent conventions.
- Name booleans as predicates where practical (`is_valid`, `has_access`).
- Keep functions focused; avoid deeply nested logic and unexplained abbreviations.
- Avoid magic numbers/strings; use named constants when helpful.
- Comments explain why, not what obvious code does.
- Remove dead code, stale comments and unused imports.

## 3. Equality and Yoda conditions
A Yoda condition puts a constant first: `16 == i` instead of `i == 16`.
It can expose accidental assignment in some C-like contexts, but is NOT a
universal industry standard. Many teams prefer natural reading order.

Use language-correct semantics and automated checks:
- JavaScript/TypeScript: prefer `===` and `!==`; enable ESLint `eqeqeq`.
  `16 == i` can still coerce types, so operand order does not solve loose equality.
- C/C++: use `==` for comparison; enable compiler warnings and static analysis.
- Python: use `==` for value equality and `is` for identity (e.g. `value is None`).
- Java: use `==` for primitives and `.equals()` for object value equality.
Do not mechanically rewrite all comparisons into Yoda style.

## 4. Functions, modules and types
- Give each function/module a clear responsibility.
- Prefer explicit interfaces and predictable return values.
- Avoid hidden side effects and global mutable state.
- Use dependency injection when it reduces coupling.
- Use types where supported; avoid unjustified `any`, unsafe casts and assumptions.
- Validate untrusted inputs at system boundaries, including on the server.
- Handle null, missing and optional values deliberately.
- Do not abstract one-off code without a real benefit.

## 5. Formatting and static analysis
Use automated formatters, linters and type checks consistently.
Examples: Prettier/ESLint/TypeScript; Ruff/Black/mypy; clang-format/clang-tidy;
Java formatters/Checkstyle/SpotBugs. Run checks before commits and in CI.
Avoid unrelated mass reformatting.

## 6. Error handling
- Never silently swallow errors.
- Handle errors where a meaningful response can be made.
- Return useful, consistent messages without exposing internals or secrets.
- Preserve diagnostic context in logs.
- Distinguish expected failures from defects.
- Use timeouts; retry only when safe, with backoff.
- Clean up resources reliably.

## 7. Git and review
- Make small, focused commits with meaningful messages.
- Use branches and pull requests where practical.
- Review diffs for correctness, security and unrelated changes.
- Resolve conflicts carefully and rerun checks.
- Use `.gitignore`; never commit passwords, tokens, keys or secrets.
- Preserve lockfiles for reproducible installs.

## 8. Testing
- Test behavior, not private implementation details.
- Unit tests for focused logic; integration tests for boundaries; end-to-end
  tests for critical user journeys.
- Include valid, invalid, missing, empty, boundary and failure cases.
- Add regression tests for fixed defects.
- Keep tests deterministic and independent where possible.
- Coverage is a signal, not proof of quality.
- Report only tests actually executed.

## 9. Security and privacy
- Treat external input as untrusted.
- Enforce authorization server-side for every protected action/resource.
- Use established authentication/session mechanisms.
- Hash passwords with suitable algorithms such as Argon2id or bcrypt; never
  store plaintext passwords.
- Use parameterized queries; safely encode output to prevent XSS.
- Apply CSRF protection where relevant and HTTPS/TLS in deployment.
- Store secrets in environment variables/secret managers, never source code.
- Do not log credentials, tokens or unnecessary personal data.
- Apply least privilege, rate limits, request-size limits and timeouts.
- Keep dependencies patched and collect only necessary data.

## 10. Database and API
Database:
- Use suitable primary/foreign keys, constraints and data types.
- Normalize where appropriate; index based on query patterns.
- Use transactions for atomic changes and versioned migrations.
- Avoid N+1 queries and unbounded result sets.
- Back up critical data and test restoration.

API:
- GET retrieve; POST create/submit; PUT replace; PATCH partially update;
  DELETE delete.
- Use meaningful HTTP status codes and consistent error bodies.
- Validate body, path and query parameters.
- Authenticate and authorize protected operations.
- Add pagination/filtering/sorting for collections.
- Make retryable operations idempotent where appropriate.
- Document contracts with OpenAPI when useful.
- Do not expose internal database models as public API contracts.

## 11. Performance, reliability and operations
- Measure before optimizing; profile real bottlenecks.
- Cache only with clear expiry/invalidation rules.
- Bound concurrency, queues, memory and request sizes.
- Use background jobs for long-running work when justified.
- Handle dependency failures gracefully.
- Monitor latency, traffic, errors and resource usage.
- Maintain backups, recovery procedures and runbooks.

## 12. CI/CD and deployment
- Separate development, staging and production configuration.
- Use reproducible builds and controlled dependency versions.
- Automate formatting, linting, type checks, tests and builds.
- Keep secrets out of source control.
- Use containers/infrastructure-as-code when justified.
- Apply migrations safely; verify health after deployment.
- Maintain rollback/roll-forward plans and monitor releases.

## 13. Documentation
- Keep README setup, configuration, run and test commands accurate.
- Document APIs, architecture, non-obvious business rules and operations.
- Record significant decisions and trade-offs.
- Document limitations and untested behavior.

## 14. AI-agent rules
- Inspect repository and Git status before modifying files.
- Do not overwrite working code wholesale.
- Analyze requirements before coding; implement in small increments.
- Explain assumptions and important changes.
- Do not add dependencies without justification.
- Run relevant commands and report exact outcomes.
- Never invent credentials, endpoints, test results or success claims.
- Ask before major scope/architecture changes.
- Keep the app runnable and update project context/decision logs.
