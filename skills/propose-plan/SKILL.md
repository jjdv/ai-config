---
name: propose-plan
description: Elaborate an initial idea into a decision-complete plan brief covering architecture, data structures, UX, UI, performance, security and other relevant aspects. Settles decisions level by level (product and system shape, architecture, design detail), researching each level with tiered subagents once the level above is settled, asks the user to decide every open direction with ask-questions (each with a recommendation), records decisions in a brief, then hands off to create-plan. Use when the user has an idea, feature or initiative that needs shaping before a plan is written, or asks to propose, design or elaborate a plan.
---

# Propose plan

{{block:tool-note}}

**Delegation:** mandatory **base** rule is the single source of truth for execution backend selection, spawn policy, advisory authorization, tiers, levels, and scout behaviour; this skill does not restate it.

Turn an idea into a **plan brief**: every key detail specified, every key decision made by the user, every key open question closed. The last step runs `create-plan` on that brief.

## Judgement gate

Run the **Judgement gate** of the **Planning-process exception** (`delegation` skill) before any delegation, tool call or brief write.

## Levels and aspects

Level definitions, the placement rule and the aspect catalogue are in `references/levels-and-aspects.md`; read it before phase 2.

Asking by level:

| Level | Asking |
| --- | --- |
| 1. Product and system shape | Ask every key-impact decision |
| 2. Architecture | Ask every key-impact decision |
| 3. Design detail | Ask every key-impact decision; implementation details are not asked |

The two classes apply at every level. **Key impact** means a choice that changes feature behaviour, performance, UX/DX, security, a success criterion, a constraint or another key aspect. **Implementation detail** is any other choice: how the agreed design is built, such as naming, module placement, helper choice or data-access shape within an agreed model. Test: if another option could change the main goal, a non-goal, the behaviour the user sees or a key aspect, it is key impact; when unsure, it is key impact.

Key-impact choices always go to `ask-questions`, recommended option first with its reason, even when one direction looks dominant, and are never recorded as `advised`. Implementation details are not asked: one with a clearly dominant direction is recorded as `advised` with its reason; one that needs a second opinion is decided by the aspect's `staff` thinker in phase 4 and recorded as `advised`.

## Roles

| Who | Does |
| --- | --- |
| Main thread (supervisor) | Dialogue with the user, `ask-questions` rounds, relay, delegation per **base** |
| `junior` | Pure lookups and fact sheets from the codebase, docs and the internet; brief file upkeep and decision log from a decision-complete spec |
| `standard` | Survey or shallow scan that needs synthesis; bounded brief sections within a given structure |
| `senior` | Consolidation of the brief (phase 6 step 1) and brief consistency; never spawns `staff` or `principal` |
| `staff` | Key thinking, proposals and second opinions on implementation details (thinkers and the phase 6 reviewer), spawned by the main thread under the **Planning-process exception**; no product implementation |
| `principal` | Advisory only for highest-complexity slices, spawned by the main thread under the **Planning-process exception**; no product implementation |

Subagents cannot ask the user: they return **draft questions** (decision, context, options, recommendation). The main thread asks them and relays answers in the next delegation. A `needs upgrade` return from a `senior` goes to the main thread, which makes the spawn.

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

Default for key thinking: `staff`, escalating to `principal` only for the criteria above; the main thread spawns it with no per-spawn approval in this process (**Planning-process exception**). Size or breadth alone is never a reason: split a large aspect into smaller thinkers for `staff`. Never spend a high tier on data gathering.

## Splitting for cost

Gathering stays on the cheap tier and judgement on the expensive one:

1. **Gather** (`junior`, or `standard` for synthesis): a bounded fact sheet with sources and paths, facts only, no recommendations. The thinker delegates the gather through Base **Execution backend selection** under the **Planning-process exception**; the main thread does not pre-gather for a judgement spawn.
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
3. Draft the main goal and non-goals from the idea and ask the user to confirm or change them with `ask-questions` (recommended option first, with its reason). Ask other questions only when they block decomposition (success criteria, hard constraints).
4. Record the confirmed main goal and non-goals as the brief's first section (junior upkeep, status `draft`).
5. Re-entry from `create-plan` (its **Design-complete gate**): when a plan audit or replan returns a key-impact question, set the brief to `draft`, look up the decision's level in the level map and enter at phase 5 for that level. Phase 4 re-runs only for aspects the answer changes downstream, then phases 6 and 7 run again. Only the returned questions are asked, in that level's round.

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

1. The main thread spawns one `staff` thinker per aspect with decisions at this level, in parallel where independent, directly under the **Planning-process exception**. Each prompt passes: idea, confirmed main goal and non-goals, project root, the key directions and decisions already made (locked: the thinker's judgement on implementation details works within them), the aspect's scope limited to this level. It passes no fact sheets: the thinker gathers its own evidence.
   A thinker that returns `needs upgrade: principal - <reason>` for a slice that meets the **Tier selection** criteria for `principal` makes the main thread spawn `principal` for that slice under the same exception, with no per-spawn approval; size alone never triggers it.
2. Each thinker returns, in the **proposal format** below, the decisions at its level checked against the confirmed main goal and non-goals; a conflict is reported as a question, never decided. Each decision is either a single justified proposal or **directions of similar value** with a recommendation. The thinker classifies each decision by the test in **Levels and aspects**.
3. Sort each decision: a key-impact decision goes to phase 5 as a question, even when one direction looks dominant; an implementation detail is recorded as `advised` with its reason and is not asked.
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
3. Ask every key-impact decision with its recommended option first. Implementation details are not asked.
4. After each round, delegate to `junior` to record answers in the brief's decision log. An answer that changes a downstream aspect or a level assignment re-runs the affected thinkers from the main thread, with the decision. Reopen an already-settled level only if the answer changes its decisions, and re-think downstream aspects.
5. Repeat the level's round only for questions that waited on an answer in the previous round, until the level has no open direction or open question; then return to phase 4 for the next level. After Level 3, no level has open items.

### 6. Consolidation

1. Delegate to `senior` to merge all decisions into the brief and run a consistency pass: contradictions, uncovered requirements, decisions without owner aspect, open questions left, and every item in the **Completeness checklist**, including its sweep for related issues.
2. The main thread spawns a `staff` reviewer directly for the consolidated brief, against the goal and the checklist below. The reviewer returns `needs upgrade: principal - <reason>` only for a specific critical, high-impact decision in the idea; the main thread then spawns `principal` for that decision under the **Planning-process exception**, never because the idea is large. Its findings go back through phase 5.
3. Present the user a short summary of the decided design and any residual risks. Wait for approval or changes.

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

## Main goal and non-goals
Main goal in one sentence, then non-goals as a list. User-confirmed before any level is settled; every later level is checked against them.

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

Decision `Source` is `user` when the user chose, and `advised` when an implementation detail was settled without asking the user (its reason in the Reason column). A key-impact decision is never `advised`. In chat, a decision, direction or question is named by its title, with its ID in brackets only as extra (e.g. `chosen option [D1]`), never by ID alone.

## Completeness checklist

Before status `approved`:

- Every decision has a level and was settled after the level above.
- Every kept aspect has a decided design and at least one decision-log row or a stated no-decision reason.
- No key-impact decision is open; each was asked, had a recommendation and a recorded answer.
- Main goal and non-goals are the brief's first section, user-confirmed, and every level's decisions were checked against them.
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

- Self-contained prompts: idea, project root, the agent's level (agents the main thread delegates to are level 2, and gatherers a thinker delegates to are level 3), aspect scope, inputs, return format. State what is out of scope and that the agent only reads unless it is the brief writer.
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
- Recording a key-impact choice as `advised` instead of asking it.
- Asking the user about an implementation detail, or settling one that needs a second opinion without the `staff` thinker.
- Deferring or dropping a related issue (**Completeness checklist**).
- Settling any level before the main goal and non-goals are user-confirmed.
- Two agents writing the brief at once.
- Running `create-plan` before the brief is `approved`.
- Handing a brief with a cross-task choice missing a decision-log row, or with two contradicting rows, to `create-plan` (**Completeness checklist**).
- Answering a key-impact question found by a plan audit in the plan instead of re-entering the brief (**Intake** step 5).
- Guessing a product or policy choice instead of asking.
