---
name: propose-plan
description: Elaborate an initial idea into a decision-complete plan brief covering architecture, data structures, UX, UI, performance, security and other relevant aspects. Settles decisions level by level (product and system shape, architecture, design detail), researching each level with tiered subagents once the level above is settled, under a recommended `senior` supervisor who classifies decisions and consults `staff`/`principal` as the model in this skill requires, asks the user to decide every key direction with ask-questions (each with a recommendation), records decisions in a brief, then hands off to create-plan. Use when the user has an idea, feature or initiative that needs shaping before a plan is written, or asks to propose, design or elaborate a plan.
---

# Propose plan

{{block:tool-note}}

**Delegation:** mandatory **base** rule is the single source of truth for execution backend selection, spawn policy, advisory authorization, tiers, levels, and scout behaviour; this skill does not restate it.

Turn an idea into a **plan brief**: every key detail specified, every key decision made by the user, every key open question closed. The last step runs `create-plan` on that brief.

## Supervisor recommendation

A `senior` supervisor is recommended for plan creation (and for replans that re-enter this skill). Recommend a `senior` supervisor; do not block on it and do not stop before any delegation, tool call or brief write because the supervisor is not on a judgement tier. A non-`senior` supervisor may still run this skill, but the consultations in **Levels and aspects**, **Roles** and the phases remain required. The supervisor classifies each decision, proposes `staff` versus `principal` for key decisions subject to user confirmation, spawns the consultations under the **Planning-process exception** (`delegation` skill), and records goal refinements, classifications, consultations, decisions and any override of a binding `staff` technical decision (with its rationale) in the brief as **Plan brief format** defines.

## Levels and aspects

Level definitions, the placement rule and the aspect catalogue are in `references/levels-and-aspects.md`; read it before phase 2.

Asking and consultation by level:

| Level | Asking and consultation |
| --- | --- |
| 1. Product and system shape | Ask every key-impact decision; consult `staff` on significant non-key decisions |
| 2. Architecture | Ask every key-impact decision; consult `staff` on significant non-key decisions |
| 3. Design detail | Ask every key-impact decision and every significant non-key decision; technical details beyond the `senior` supervisor's competence are decided bindingly by `staff` and are not asked as choices |

The supervisor classifies every decision at every level into one of these classes; a thinker may propose a class, but the supervisor's classification governs and is recorded:

- **Key impact** means a choice that changes feature behaviour, performance, UX/DX, security, a success criterion, a constraint or another key aspect. Test: if another option could change the main goal, a non-goal, the behaviour the user sees or a key aspect, it is key impact; when unsure, it is key impact. Key-impact choices are proposed and discussed with `principal`, or with `staff` for less complex or small/narrow plans or decisions (the supervisor proposes the tier, subject to user confirmation); they always go to `ask-questions`, recommended option first with its reason, even when one direction looks dominant, are never recorded as `advised`, and the user is the main direction-steering unit and decision maker.
- **Significant non-key** is a choice that is not key impact but still significantly impacts the final solution or an important part of it (for example a component boundary, data shape or flow inside an agreed direction, where the options would lead to materially different build work). It is consulted with `staff`, who provides the decision proposal; the user approves or amends it in consultation with `staff` (phase 5), and it is recorded as `user`.
- **Technical beyond `senior` competence** is a remaining technical detail whose complexity or importance goes beyond the `senior` supervisor's competence. It is consulted with `staff`, and `staff` makes a binding decision for it; it is not asked as a choice and is recorded as `advised` with the classification, the consultation and the binding reason. The user may override a binding decision; the supervisor records the override and its rationale, and the amended decision is then recorded as `user`.
- **Implementation detail** is any other choice: how the agreed design is built, such as naming, module placement or helper choice within an agreed model, within the supervisor's competence. It is not asked: one with a clearly dominant direction is settled by the supervisor (or the `senior` author) and recorded as `advised` with its reason; one that needs a second opinion is taken to the aspect's `staff` thinker in phase 4 and recorded as `advised` unless the supervisor classifies it technical beyond `senior` competence above.

## Roles

| Who | Does |
| --- | --- |
| Supervisor (recommended `senior`; soft fallback to a non-`senior` supervisor, consultations still required) | Dialogue with the user, goal refinement with `staff` and the user, classification of every decision, proposing `staff` versus `principal` for key decisions subject to user confirmation, spawning consultations, `ask-questions` rounds, relay, delegation per **base** |
| `junior` | Pure lookups and fact sheets from the codebase, docs and the internet; brief file upkeep and decision log from a decision-complete spec |
| `standard` | Survey or shallow scan that needs synthesis; bounded brief sections within a given structure |
| `senior` as delegated author/consolidator | Consolidation of the brief (phase 6 step 1) and brief consistency when delegated the consolidation; never spawns `staff` or `principal`, returns `needs upgrade` to the supervisor |
| `staff` | Goal refinement with the supervisor and user; key thinking for less complex or small/narrow decisions; decision proposals for significant non-key decisions; binding decisions for technical details beyond `senior` competence; second opinions on implementation details (thinkers and the phase 6 reviewer), spawned by the supervisor under the **Planning-process exception**; no product implementation |
| `principal` | Advisory only for key decisions on complex or high-impact slices, proposed by the supervisor and spawned by the supervisor under the **Planning-process exception** after user confirmation of the proposed tier; no product implementation |

Subagents cannot ask the user: they return **draft questions** (decision, context, options, recommendation). The supervisor asks them and relays answers in the next delegation or consultation. A `needs upgrade` return from a delegated `senior` goes to the supervisor, which makes the spawn.

## Tier selection

Pick per aspect and level from importance, complexity and blast radius, not once per run. A `minor` aspect gets no own gather or thinker: fold it into the closest related aspect's thinker.

| Work | Tier |
| --- | --- |
| Pure lookups | `junior` |
| Reading code, docs, web sources; inventories; fact sheets; brief upkeep; status | `junior` |
| Survey or shallow scan that needs synthesis | `standard` |
| Consolidation; well-understood aspect, one clear option space at plan level | `senior` |
| Key thinking, review of the consolidated brief | `staff` |
| Well-scoped aspect of high complexity: subtle interactions, hard trade-offs, intricate logic where `staff` would likely fail; or a critical, high-impact decision that is hard to reverse (core architecture, security model, data model migration, performance-critical paths), or the hardest deep problem in a bounded scope | `principal` |

Default for key thinking: `staff` for less complex or small/narrow decisions, `principal` only for the criteria above; for a key decision the supervisor proposes the tier and spawns it under the **Planning-process exception** only after the user confirms that proposal. Size or breadth alone is never a reason: split a large aspect into smaller thinkers for `staff`. Never spend a high tier on data gathering.

## Splitting for cost

Gathering stays on the cheap tier and judgement on the expensive one:

1. **Gather** (`junior`, or `standard` for synthesis): a bounded fact sheet with sources and paths, facts only, no recommendations. The thinker delegates the gather through Base **Execution backend selection** under the **Planning-process exception**; the supervisor does not pre-gather for a judgement spawn.
2. **Think** (`staff` by default, `principal` by complexity): the thinker gathers within **Authorization**, then decides from its evidence.

Facts only the user can supply return as **draft questions** for the main thread to relay.

## Parallelism

Look for parallel work at every phase, then decide per set of tasks:

- **Parallel** (same turn, several delegations): independent aspects, independent gather tasks, read-only investigations, anything with no shared written files and no data dependency.
- **Sequential**: tasks that may write the same files (the brief is written only by one agent at a time), and a thinker that depends on another aspect's decision.
- Levels decide order: settle a level before researching the next. Within a level, thinkers for independent aspects run in one parallel wave; aspect dependencies decide order: upstream aspects (for example data model) before downstream ones when the answer changes the options.

## Phases

### 1. Intake

1. Restate the idea in one paragraph and fix the **project root**. An idea from an `assess-scope` report takes its findings, ids, evidence and agreed improvements from the conversation as input.
2. Delegate to one `standard` to survey the project context (conventions, existing architecture, relevant code, prior decisions) and return a fact sheet with proposed `<slug>`.
3. Refine the main goal and non-goals with `staff` together with the user: take the goal as proposed from the user, spawn a `staff` goal-refinement consultation under the **Planning-process exception** (brief: the idea and the proposed goal, no pre-gathered evidence), present the refined wording and any alternatives it returns, and ask the user to confirm or change them with `ask-questions` (recommended option first, with its reason). Ask other questions only when they block decomposition (success criteria, hard constraints). The brief's goals also always include the standing clean-solution goal in **Plan brief format**, recorded without a confirmation round and never refined away.
4. Record the confirmed main goal and non-goals, plus the standing clean-solution goal, as the brief's first section (junior upkeep, status `draft`), with the goal refinement and its consultation noted there; a contested refinement also gets a decision-log row.
5. Re-entry from `create-plan` (its **Design-complete gate**): when a plan audit or replan returns a key-impact or significant non-key question, set the brief to `draft`, look up the decision's level in the level map and enter at phase 5 for that level (with phase 4 re-run first where a consultation is needed to form the proposal); a technical detail beyond `senior` competence returns for a binding `staff` decision instead of a question. Phase 4 re-runs only for aspects the answer changes downstream, then phases 6 and 7 run again. Only the returned questions are asked, in that level's round.

### 2. Aspect decomposition

1. Delegate to `junior` (or use the fact sheet) to list candidate aspects from the catalogue in the reference.
2. Drop aspects that the idea or the non-goals do not touch, recording each with a reason as the reference defines.
3. For each kept aspect set importance, complexity, tier and dependencies, as the reference defines.
4. Drop aspects that the idea and its non-goals do not touch, recording each with a reason. Ask only a drop that touches the main goal or a non-goal (key impact), with one `ask-questions` question, recommended option first. Settle importance, complexity and tiers without asking.

### 3. Shallow scan and level assignment

1. Delegate to `standard` in parallel per aspect (or one for all small ones) for a shallow scan only: open decisions, dependencies on other aspects, no options analysis.
2. Assign every open decision to a level by the placement rule and record the map (aspect, decision, level, dependencies) in the brief.
3. Start at Level 1. Phases 4 and 5 repeat per level, top-down.

### 4. Proposal per level

1. The supervisor classifies the level's decisions from the level map and shallow scan (classes in **Levels and aspects**) and spawns consultations directly under the **Planning-process exception**, in parallel where independent: for key decisions, `principal`, or `staff` for less complex or small/narrow ones, only after the user has confirmed the supervisor's proposed tier (batched per level with the preceding round where one ran, otherwise a short confirmation round before the spawn); for significant non-key decisions and for technical details beyond `senior` competence, one `staff` thinker per aspect. Each prompt passes: idea, confirmed main goals and non-goals (including the standing clean-solution goal), project root, the key directions and decisions already made (locked: the thinker's judgement on implementation details works within them), the aspect's scope limited to this level. It passes no fact sheets: the thinker gathers its own evidence.
   A thinker that returns `needs upgrade: principal - <reason>` for a slice that meets the **Tier selection** criteria for `principal` makes the supervisor propose `principal` for that slice to the user and, on confirmation, spawn it under the same exception; size alone never triggers it.
2. Each thinker returns, in the **proposal format** below, the decisions at its level checked against the confirmed main goals and non-goals; a conflict is reported as a question, never decided. Each decision is either a single justified proposal or **directions of similar value** with a recommendation. The thinker proposes a class for each decision by the tests in **Levels and aspects**; the supervisor confirms or revises the classification and records it.
3. Sort each decision by the supervisor's classification: a key-impact decision goes to phase 5 as a question, even when one direction looks dominant; a significant non-key decision goes to phase 5 as the `staff` proposal for the user to approve or amend in consultation with `staff`; a technical detail beyond `senior` competence is settled by the binding `staff` decision, recorded as `advised` with its reason and not asked (the user may override it in phase 6 step 3 or later, with the rationale recorded); any other implementation detail is recorded as `advised` with its reason and is not asked.
4. A new aspect reported by a thinker goes through phase 2 step 3 and a shallow scan (phase 3); its decisions are assigned to levels. It is handled at the current level only for decisions assigned to that level; the others are deferred to their level.

Proposal format returned by a thinker:

```
Aspect: <name>
Level: <1 | 2 | 3>
Findings: <facts that drive the choice, with sources>
Proposal: <the recommended design, concrete enough to plan from>
Directions (only when similar value):
  - <option title> [<id>]: <benefit> / <cost> / <risk>
Recommendation: <direction title [id] or the proposal>, <reason in one sentence>
Questions: <decision title | context | option titles | recommended option title>
Cross-aspect impact: <aspects affected, level reassignments, new aspects missing from the list>
Missing facts: <what only the user can supply, or none>
```

### 5. Ask-questions rounds

1. Ask one level at a time. Each level's pass is one batched round: every open question of the pass goes to the user in the same turn, as `{{tool:ask-user}}` calls of up to 4 questions each (`ask-questions` Batching for call size). List aspects upstream first; a question whose answer depends on another open question of the pass waits for the next round at this level.
2. Every question carries a **recommended option**, listed first and marked, with the reason it is recommended.
3. Ask every key-impact decision with its recommended option first, and every significant non-key decision as its `staff` proposal (recommended option first, with its reason), for the user to approve or amend in consultation with `staff`; where the user amends a `staff` proposal, the supervisor takes the amendment back to `staff` for its view before recording it, unless the user states the amendment as final. Implementation details and binding technical decisions are not asked as choices.
4. After each round, delegate to `junior` to record answers in the brief's decision log, with each row's Reason carrying the supervisor's classification, the consulted tier and any override rationale. An answer that changes a downstream aspect or a level assignment re-runs the affected thinkers from the supervisor, with the decision. Reopen an already-settled level only if the answer changes its decisions, and re-think downstream aspects.
5. Repeat the level's round only for questions that waited on an answer in the previous round, until the level has no open direction or open question; then return to phase 4 for the next level. After Level 3, no level has open items.

### 6. Consolidation

1. Consolidate all decisions into the brief and run a consistency pass: contradictions, uncovered requirements, decisions without owner aspect, open questions left, and every item in the **Completeness checklist**, including its sweep for related issues. The supervisor does this itself when it is the `senior` supervisor; otherwise it delegates the consolidation to `senior` through Base **Execution backend selection**.
2. The supervisor spawns a `staff` reviewer directly for the consolidated brief, against the goal and the checklist below. The reviewer returns `needs upgrade: principal - <reason>` only for a specific critical, high-impact decision in the idea; the supervisor then proposes `principal` for that decision to the user and, on confirmation, spawns it under the **Planning-process exception**, never because the idea is large. Its findings go back through phase 5.
3. Present the user a short summary of the decided design, the binding `staff` technical decisions (so the user can override any of them, with the rationale then recorded), and any residual risks. Wait for approval or changes.

### 7. Handoff to create-plan

1. Every **Completeness checklist** item holds, then brief status is `approved`. Brief path: `<project-root>/.local/<slug>/brief.md`.
2. Run `create-plan` with the project root, slug, brief path and the instruction to treat the brief as locked decisions: list it in Context references, keep every decision in the plan's Decisions section, and carry open items into Open questions only if the user deferred them.
3. After `create-plan` finishes, report the plan path and the single next command.

## Plan brief format

One file, `<project-root>/.local/<slug>/brief.md`, written and updated only by one agent at a time (`junior` for upkeep, `senior` for consolidation). Add `.local/` to the project's ignore file when missing.

```markdown
---
brief: true
status: draft | approved
slug: <slug>
last_updated: YYYY-MM-DD
---

# <Idea title>

**Project root:** `/absolute/path`

## Main goals and non-goals
Main goal in one sentence, then the standing clean-solution goal, then non-goals as a list. The standing goal is always present: a clean solution with flows, processes and target data structures as intended in the tools, helpers, libraries and applications used or newly implemented. Judge every data-structure and implementation-option choice against it; a choice that fights intended design needs explicit justification in its decision-log Reason. The main goal and non-goals are user-confirmed before any level is settled; every later level is checked against all goals.

## Success criteria and constraints
Success criteria and hard constraints, measurable where possible.

## Aspects
| Aspect | Tier used | Status | Summary |
| --- | --- | --- | --- |
| architecture | staff | decided | one line |

## Level map
| Aspect | Decision | Level | Dependencies |
| --- | --- | --- | --- |
| data | storage choice | 2 | none |

## Decision log
| ID | Level | Aspect | Decision | Alternatives rejected | Reason | Source |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | 2 | data | chosen option | other options | why | user / advised |

## Design by aspect
### <aspect>
Concrete design: components, flows, data structures and schemas, UX flows, UI elements and states, performance budgets, threat model and controls, as relevant. Implementation-ready detail, no open choices.

## Dependencies and sequencing hints
Ordering constraints between parts, parallelizable parts, external prerequisites.

## Verification and acceptance
How each success criterion is verified.

## Risks and mitigations

## Open questions
Only items the user explicitly deferred, each with owner and blocking task area. Empty otherwise.

## Evidence
Fact-sheet summaries with paths and sources.
```

Decision `Source` is `user` when the user chose, approved or amended the decision (key-impact and significant non-key decisions, and a binding technical decision the user overrode), and `advised` when an implementation detail or a binding technical decision beyond `senior` competence was settled without asking the user as a choice (its reason in the Reason column). A key-impact decision is never `advised`. The Reason column also carries the supervisor's classification (key, significant non-key, technical beyond `senior` competence, or implementation detail), the tier consulted (`staff` or `principal`, with the user's confirmation for a key decision), and any override of a binding decision with its rationale. In chat, a decision, direction or question is named by its title, with its ID in brackets only as extra (e.g. `chosen option [D1]`), never by ID alone.

## Completeness checklist

Before status `approved`:

- Every decision has a level and was settled after the level above.
- Every kept aspect has a decided design and at least one decision-log row or a stated no-decision reason.
- No key-impact decision is open; each was asked, had a recommendation and a recorded answer, and was proposed and discussed with `principal` or (for less complex or small/narrow ones) `staff`, on the supervisor's user-confirmed tier proposal.
- No significant non-key decision is open without a `staff` proposal the user approved or amended in consultation with `staff`; every technical detail beyond `senior` competence has a binding `staff` decision recorded, or a recorded user override with its rationale.
- Main goals and non-goals are the brief's first section: the main goal and non-goals user-confirmed after refinement with `staff` together with the user (the refinement and consultation noted there), the standing clean-solution goal always present, and every level's decisions — including data-structure and implementation-option choices — checked against all goals, with explicit justification recorded for any choice that fights intended design.
- Every decision-log row carries its classification, consulted tier and source per **Plan brief format**.
- Success criteria and constraints are explicit.
- Security, performance and failure modes are addressed or dropped with a reason.
- Verification covers every success criterion.
- No contradiction between aspects.
- Every cross-task choice (the Decisions paragraph of `create-plan` § Authoring tasks) has a decision-log row; a choice that exists only in a design section does not count.
- No two decision-log rows contradict each other, and each **Design by aspect** section agrees with its rows.
- Non-goals are listed explicitly in the brief's first section; an empty list is allowed only with a stated reason.
- Every related issue raised by the idea, the scans or a thinker is covered by an aspect, a decision or a design section. An issue completely unrelated to the main goal and scope is a listed non-goal with its reason, never dropped silently or left as a TODO. An uncovered related issue returns to phase 2 (new aspect) or phase 4 (new decision).

## Spawning

Use Base **Execution backend selection** for execution tiers and Base **Spawn policy** for native invocations. For a narrow gather, delegate to `junior` in the foreground with a short description and a self-contained prompt.

- Self-contained prompts: idea, project root, the agent's level (agents the supervisor delegates to are level 2, and gatherers a thinker delegates to are level 3), aspect scope, inputs, return format. State what is out of scope and that the agent only reads unless it is the brief writer.
- Draft questions give a title for every referenced option, decision and item; an ID may follow in brackets, never alone.
- Thinker prompts include the inputs listed in **Proposal per level** step 1 and the proposal format; they carry no fact sheets, and the thinker gathers its own evidence under the **Planning-process exception**.
- Brief writer prompts include an Authorization block: project root, may write only `.local/<slug>/`, no commit.
- Advisory delegations (`staff`, `principal`, and gather lanes on `junior`, `standard`, or `senior`): **Authorization** per **base** **Advisory spawn authorization** (advisory brief on thinker spawns).
- Parallel delegations go in the same turn; wait for the whole wave before the next phase.
- Do not dump raw subagent output into chat; relay only what the user must decide or verify.

## Anti-patterns

- Gathering data in the main thread or with a high tier.
- Asking a question without a recommendation, or one whose options are not of similar value.
- Asking aspects in parallel rounds when a downstream answer depends on an upstream one.
- Recording a key-impact choice as `advised` instead of asking it, or settling a key or significant non-key choice without the required `principal`/`staff` consultation and user decision.
- Spawning `principal` for a key decision without the user having confirmed the supervisor's proposed tier, or skipping the consultations because the supervisor is not `senior` (the soft fallback keeps them required) or stopping the process solely because the supervisor is not `senior` or not on a judgement tier.
- Asking the user to choose an ordinary implementation detail or a technical detail beyond `senior` competence as if it were only advisory, instead of recording the dominant direction or the binding `staff` decision (subject to a recorded user override); or settling a detail that needs a second opinion without the `staff` thinker.
- Deferring or dropping a related issue (**Completeness checklist**).
- Settling any level before the main goal and non-goals are user-confirmed and the standing clean-solution goal is recorded.
- Two agents writing the brief at once.
- Running `create-plan` before the brief is `approved`.
- Handing a brief with a cross-task choice missing a decision-log row, or with two contradicting rows, to `create-plan` (**Completeness checklist**).
- Answering a key-impact question found by a plan audit in the plan instead of re-entering the brief (**Intake** step 5).
- Guessing a product or policy choice instead of asking.
