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
