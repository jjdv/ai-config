---
name: create-plan
description: "Create or update implementation plans for sequential-implementation: small tasks (one outcome, bounded scope, acceptance check) with a decided Agent each, a Decisions section for cross-task choices, notes/ for scout findings, and check-plan as the single owner of readiness rules (read before authoring, run as the final audit until READY). Authoring is delegated (scouts at the lowest fitting tier, senior author) under a recommended `senior` supervisor who classifies decisions and consults `staff`/`principal` per the model in `propose-plan`, and needs an approved `propose-plan` brief first. Includes replan mode when sequential-implementation reports a plan issue. Use when drafting a plan, extending phases, re-syncing after completed tasks, replanning, or before telling the user to run sequential-implementation. Author plans to minimize user manual work and execution-time gates (gate budget, batched authoring questions, chat-first handoffs aligned with sequential-implementation). Also use for planning a website/page-group migration (routes, domains, blocks or page types from a reference repo; \"plan a migration\", \"create migration plan\", migration scope) — load references/migration-workflow.md."
---

# Create Plan

{{block:tool-note}}

**Delegation:** mandatory **base** rule is the single source of truth for execution backend selection, spawn policy, advisory authorization, tiers, levels, and scout behaviour; this skill does not restate it.

Produce and maintain plans structured for **`sequential-implementation`**. A task is **small**: one outcome, bounded scope, an acceptance check, references to cross-task decisions and notes, and a decided Agent (the lowest tier whose scope fits, per the task-to-tier mapping). Tasks are not decision-complete specs: the supervisor running the plan writes the spec for each task at run time from the task, the **Decisions** section and the notes. Plan effort goes into making tasks small enough for low-tier Agents. A task whose spec cannot be written at run time from the task, the **Decisions** and the notes is a plan issue (**Replan mode**), not something the executor guesses.

**Contract:** A plan is **handoff-ready** only when `check-plan` returns `READY`, i.e. a **fresh chat** can run `{{tool:skill-prefix}}sequential-implementation <plan-path>` with **no prior context**.

## Supervisor recommendation

A `senior` supervisor is recommended for plan creation and replanning (every mode, including extend, re-sync and replan). Recommend a `senior` supervisor; do not block on it and do not stop before any spawn, tool call or plan write because the supervisor is not on a judgement tier. A non-`senior` supervisor may still run this skill, but the decision consultations remain required: the supervisor classifies each decision per `propose-plan` § Levels and aspects (key, significant non-key, technical beyond a `senior` supervisor's competence, or ordinary implementation detail), proposes `staff` versus `principal` for key decisions subject to user confirmation, spawns the consultations under the **Planning-process exception** (`delegation` skill), and records goal refinements, classifications, consultations, decisions and any user override of a binding `staff` technical decision (with its rationale) in the brief's decision log and the plan's **Decisions** Reason/Source per **Brief entry gate** and **Decisions** below. The main goal itself is proposed from the user and refined with `staff` together with the user in `propose-plan` Step 1. Main goal; a goal refinement needed while authoring or replanning returns there, never edited in silently.

## Brief entry gate

Authoring (new plan, extend, re-sync, replan) starts only when `.local/<slug>/brief.md` has frontmatter `status: approved` and covers scope: main goals and non-goals, and key decisions. When the brief is missing or incomplete, run `propose-plan` (all five steps) in all modes, and author only once the brief is approved; do not write plan text from a draft or incomplete brief.

- **Locked:** the brief's main goals and non-goals are locked, and so is any Decisions row, whatever its Source. A contradiction found while authoring (in a task, a Decisions row or a replan change) stops the work and goes back to the user, through the brief (`propose-plan` Step 1. Main goal, with a `staff` goal refinement together with the user where the goal itself is in question); it is never edited in silently.
- **Key-impact choice found while authoring** (as defined in `propose-plan` § Levels and aspects): the supervisor classifies it key, proposes `principal` (or `staff` for a less complex or small/narrow decision) subject to user confirmation, and only then spawns that consultation with the locked brief as guidance; the user, as main direction-steering unit and decision maker, is asked the key question itself in a following batched `{{tool:ask-user}}` round after that consultation returns (confirm tier, consult, then ask — not in the confirmation round; see **Design-complete gate**), recommended option first with its reason. `junior` records the answer, the classification and the consultation in the brief's decision log (Source `user`), then the plan's **Decisions** cites it.
- **Non-key decision found while authoring:** the supervisor classifies it significant non-key or technical beyond `senior` competence per `propose-plan` § Levels and aspects. A significant non-key decision is consulted with `staff`, whose proposal the user approves or amends in consultation with `staff` in the pass's batched round; `junior` records it in the brief's decision log with Source `user`, the classification and the consultation. A technical detail beyond `senior` competence is consulted with `staff`, whose decision is binding; it is not asked as a choice, `junior` records it with Source `advised`, the classification, the consultation and the binding reason, and a user override is recorded with its rationale (Source then `user`). Either is returned by the author as `needs upgrade: staff - <reason>` for the supervisor to spawn under the **Planning-process exception**. A key-impact choice is never settled this way.
- **Implementation detail found while authoring** (as defined in `propose-plan` § Levels and aspects, within the supervisor's competence): a clearly dominant direction is settled by the author; one that needs a second opinion is returned as `needs upgrade: staff - <reason>` and the supervisor takes it under the **Planning-process exception**, with the locked brief as guidance. `junior` records the result in the brief's decision log with Source `advised`, its classification and its reason. It is not asked. A key-impact choice is never settled this way.
- **Design-complete gate:** before authoring starts, the brief settles every cross-task choice (each has a decision-log row carrying its classification and consultation) and passes the brief-readiness items in `propose-plan`'s Completeness checklist. A key-impact or significant non-key question that an audit or a replan finds (not authoring) returns the work to the brief: `propose-plan`'s re-entry item in Step 5. Plan writing and handoff to create-plan (at the step for the question's level, with its consultation) settles it, and only then is the plan edited; a technical detail beyond `senior` competence returns for a binding `staff` decision instead. All key-impact and significant non-key questions for one pass go to the user in one batched `{{tool:ask-user}}` round; implementation details and binding technical decisions are not in it as choices.

## Readiness: check-plan is the single owner

`check-plan` owns every readiness rule (structure, linked artifacts, task fit, agents, notes, conditional and convention checks). This skill does not restate them.

- **Before authoring:** read `{{path:skills}}/check-plan/SKILL.md` and author so that every check passes.
- **At the end:** run `check-plan` as an audit (Workflow step 7) and fix reported gaps until `READY`.

## Execution

The supervisor (recommended `senior`, soft fallback per **Supervisor recommendation**) supervises; plan authoring is delegated:

1. **Scouts:** Delegate through Base **Execution backend selection** at the lowest tier per the task-to-tier mapping (`junior` for narrow scouting; `standard` when synthesis is required), split by area (code, docs, conventions, external sources). Scouts are read-only for the repo; their only write is their own notes file under `.local/<slug>/notes/`, named in the authorization block of the delegation prompt.
2. **Author:** Delegate to `senior` through Base **Execution backend selection** to write the plan, passing this skill's text, `check-plan`'s SKILL.md path, project root, scope, the approved brief path (required by the **Brief entry gate**) and the note paths. The author is a sub-supervisor for scouting and authoring subtasks only (no `staff` or `principal` spawns, per the **Planning-process exception**): for key analysis it returns `needs upgrade: <staff or principal> - <reason>`, and the supervisor classifies it, proposes the consulted tier for a key decision subject to user confirmation, then spawns that agent. It writes plan text against the locked brief and decisions, and runs the per-phase self-check (**Authoring rules**, rule 15) after each phase. A `principal` **Agent** recorded for a plan task still needs **Agent approvals**.
3. **Questions:** a subagent cannot ask the user. It returns questions, classifications and proposed `principal` Agents; the supervisor batches the key-impact and significant non-key questions, the proposed consulted tiers for key decisions, and binding `staff` technical decisions (for a possible recorded override) into one `{{tool:ask-user}}` round per pass (see **User-facing wording** and **Design-complete gate**), then spawns any confirmed key consultations; the key question itself is asked in a following batched round after that consultation returns (confirm tier, consult, then ask — not in the confirmation round), then delegates to the author again with the answers.
4. **Audit:** the supervisor runs the `check-plan` audit after the author returns, in the mode Workflow step 7 names (**Audit modes** in `check-plan`).

Task execution later uses each task's **Agent**.

**User-facing wording:** Plan and task files keep ids for tracking; **chat** matches `sequential-implementation` (**User-facing reports**, **Operator gates**, **User actions**, **User-reported results**):

- **Reports and questions:** name tasks, decisions, **gates**, sections and findings by title or short plain-language description; id or gate code in brackets only when titles need disambiguation (e.g. `Cache invalidation [D2]`, `OVH-G1 lock test [UG3]`), **never by id or code alone**. Question wording follows the `ask-questions` skill.
- **Operator gates:** each gate has a **human title**, **place in the flow** (phase/milestone), **purpose**, **runbook or script**, **record in** (`gate-results` section), and **unblocks** (agent milestones named by title). Group gates that the operator runs in one session into **one gate row** (one harness, one relocation day) — do not scatter many ⏸ rows for the same milestone.
- **When the user must act:** **Operator handoff**, **Operator gates**, and runbook text must be paste-ready for the executor: classify steps into operator sets **A** / **C** vs agent set **B** (see **instructions** **Staged gate relay**). Runbooks supply fenced commands for operator steps; label or order steps so the executor knows what is **B** (read-only verify, diffs — no secrets). At execution time the supervisor sends **A** first, runs **B** after user reply, then **C** adapted from **B** — **instructions** shape. State that the user may **reply in chat only**; the executor updates the plan and `gate-results.md`. The user is never required to edit plan or task files or to mirror **Implementation order**, **Agent approvals**, **Open questions**, or task **Status**.
- **Authoring:** batch open key-impact and significant non-key choices, with the supervisor's proposed consulted tier for each key decision, into one `{{tool:ask-user}}` round when possible, each with its recommended option first and a reason (ordinary implementation details and binding technical decisions are not asked as choices); do not structure the plan so the user must confirm each phase or approve `junior`/`standard`/`senior` work task by task.

**Migration planning** (website/page-group migration, "plan a migration of these pages"): read `references/migration-workflow.md` and follow it; it authors through this skill. Do not load it for other plans.

## Mandatory triggers (run this skill)

Read and follow this skill **before finishing** when **any** of:

| Trigger | Action |
| --- | --- |
| **New plan** | **Supervisor recommendation** and **Brief entry gate**, then **Workflow (new plan)** |
| **Plan extended** (new phase/task, parity round, scope change) | **Supervisor recommendation** and **Brief entry gate**, then **Plan update workflow**, then the audit |
| **Batch completion** (many tasks marked ✅ outside sequential-implementation) | **Supervisor recommendation** and **Brief entry gate**, then **Out-of-band completion** |
| **Plan issue reported** by `sequential-implementation` | **Supervisor recommendation** and **Brief entry gate**, then **Replan mode** |
| **Pre-flight failed** (`check-plan` not `READY`) | **Supervisor recommendation** and **Brief entry gate**, then fix the reported gaps with this skill, then re-run the audit |
| **Conventions/docs changed** after plan was `ready` | **Supervisor recommendation** and **Brief entry gate**, then update **Context references** and affected tasks, then the audit |

**After every structural edit** (phases, order, decisions, context refs, fresh chat handoff): re-run the audit before replying done, in the mode **Audit modes** in `check-plan` gives for that edit.

## Self-contained entry point

A plan is the **sole starting context** for a fresh chat and throughout execution. Detail lives in linked files, not chat history. Required sections are listed in **Required plan structure**.

**Ready gate:** `status: ready` or `in_progress` only after the audit returns `READY` (`complete`: all tasks ✅ and scoreboard/acceptance met if applicable).

## Alignment with sequential-implementation

| Contract piece | create-plan | sequential-implementation |
| --- | --- | --- |
| Structure | **Required plan structure** | Pre-flight (`check-plan`) |
| Task | Small task: goal, scope, acceptance, Decisions refs, notes, Agent | Supervisor writes the spec at run time and delegates to the task's Agent |
| Agent | **Agents** | Runs each task with its Agent; reports plan issues |
| Order | **Open tasks only** | Fails if ✅ IDs listed |
| Progress | **Plan maintenance** | Supervisor updates after each task |
| Plan issue | **Replan mode** | Reports the issue and stops the affected tasks |
| Autonomy | § **Autonomy & authorization** (when present) | Pauses only on plan **User escalation** |
| Scope | § **Scope boundary** | Agent respects; unapproved shared changes or scope expansion → escalate |
| User manual work / gates | **Gate budget (authoring)**; minimal **Open questions**; **Operator handoff** for rare milestones; § **User escalation required** | **User-facing reports**, **User actions**, **User-reported results**; staged **A → B → C** per **instructions**; supervisor updates plan from chat |

## Gate budget (authoring)

Minimize how often execution pauses for the user and how much they do outside the agent loop.

| Lever | Use |
| --- | --- |
| **Decisions + brief** | Resolve cross-task choices at authoring (scouts, brief, **Decisions**); split so `junior`/`standard`/`senior` agents run without per-task approval. |
| **Autonomy & authorization** | When multi-session work justifies it, pre-approve safe ops (dev server, read-only prod compare, plan-scoped edits) so routine environment use does not pause the run. |
| **Operator handoff** | Explicit user steps only for rare milestones: deploy, prod credentials, irreversible external effects, only when authority, access or an unresolved product/policy decision prevents executor action; group compatible milestones and keep **agent set B** (read-only verify, diffs, local scripts without secrets) with the executor — not in the operator checklist. Classify every candidate operator step with the **instructions** **Classification test** before assigning it: a step the executor can run without secrets, live-prod access, an irreversible external effect, or a human-only UI/approval is **B**, never operator **A**/**C** — local builds, hashing, and read-only verification included. Keep an agent-runnable step in **A**/**C** only with a justification recorded in the gate row's **Purpose** naming the external authority or independence value the operator's run provides (for example an attestation only the user can produce); the user may still waive it at runtime, and the executor then runs the step as **B** and records the waiver. Each gate runbook: fenced commands for **A**/**C**; optional **Agent verification (B)** section listing what the executor runs after operator **A**. So `sequential-implementation` can relay **A → B → C** per **instructions** without the user opening files. |
| **Implementation order** | Within dependency order, sequence tasks so unavoidable user/operator gates fall together (same operator session or same user escalation) instead of interleaved with autonomous tasks, minimizing separate pause episodes; never reorder against a true dependency or a gate's **Unblocks** place-in-flow. |
| **Open questions** | Few rows; **Blocks** only tasks that truly cannot proceed; resolve at authoring when scouts or the brief can settle them. |
| **Agent approvals** | Only a plan task whose Agent is `principal`; planning consultations need no **Agent approvals** row (a key decision's consulted tier still needs the user's confirmation of the supervisor's proposal); no user gates for lower tiers. |
| **Fresh chat handoff** | **Continue autonomously** through **Implementation order**; repair plan issues automatically; pause only for unresolved user input under § **User escalation required** or missing `principal` approval. |

Group independent key-impact and significant non-key questions (with the proposed consulted tier for each key decision) into one round; ordinary implementation details and binding technical decisions never become choice questions; do not group dependent decisions or bypass required authorization or consultations. Honor confirmed scope and existing approvals, including specific shared paths/actions. The executor owns bookkeeping and accepts chat-only results. `check-plan` audits these requirements under **User work and execution gates**.

Do not author optional per-phase confirm tasks, redundant approval rows, or handoff bullets that tell the user to maintain plan progress.

## Plan lineage (parent → child)

When a plan's goal **shipped** but follow-on work remains (e.g. migration shell complete, parity continues):

1. Mark parent `status: complete`; remove open IDs from **Implementation order**; cancel or supersede closure tasks that no longer match intent (note in phase table).
2. Create **child plan** (e.g. `<domain>-parity-plan.md`) linked from parent **Context references**; child references parent artifacts — do not duplicate history.
3. Update the parent index (e.g. `existing-website-migration-plan.md`) entry point to the child.

## Optional sections (migration / parity plans)

Add when the plan needs autonomous multi-session execution or domain-vs-global boundaries. **Patterns only** — thresholds and paths live in the plan.

### `## Autonomy & authorization`

| Subsection | Purpose |
| --- | --- |
| **User intent** | Autonomous within domain scope; escalate only per rules below |
| **Pre-approved operations** | Dev server, Playwright/parity scripts, prod compare (read-only), plan-scoped edits, plan-authorized CMS import, etc. |
| **Auto-decisions** | When the supervisor/subagent proceeds without user (clear majority target, S/M gap fixes in domain scope) |
| **User escalation required** | Non-obvious product/policy choices, ties with global impact, unapproved global/shared changes or scope expansion (honor specific paths/actions already approved in **Scope boundary**), Tier D last resort, commit/deploy/credentials unless pre-approved here; `principal` only per **Agent approvals** — not routine `junior`/`standard`/`senior` work or per-phase check-ins |
| **Delegation template** | **Authorization** block copied into every task prompt: project root, allowed operations, unapproved shared changes and scope expansion, "do not update the plan", escalation pointer |

Overrides **External environment boundary** for operations pre-approved here (e.g. a plan-authorized CMS import).

### `## Scope boundary` (domain migration plans)

Required when the plan changes shared or root configuration (check-plan D2); otherwise optional.

| | |
| --- | --- |
| **Domain scope** | Paths/components autonomous agents may edit (e.g. one domain's block directory, its CMS schemas) |
| **Global / shared scope** | Theme tokens, `components/ui/`, shared blocks, layout shell — execute specifically approved paths/actions; propose unapproved changes for user approval |
| **Promote-to-shared rule** | Domain pattern → global primitive requires user approval unless the specific shared change is already approved |

Read the project's own structure reference (`.agents/skills/project-best-practices/references/<topic>.md`, or the project-best-practices router) when listing paths and it exists.

### Phase retrospectives

On multi-phase plans (analysis → implementation → verify) add **report-only** retro tasks:

| When | Task ID pattern | Output |
| --- | --- | --- |
| After target survey / lock | `N.3` optional | `notes/retro-<phase>.md` (Notes out) |
| After gap analysis, before fixes | `N.4` **recommended** | Replan implementation order |
| After fix slices, before final pass | `N.R` **recommended** | Trim or extend final verify scope |

Sections: **Went well** · **Didn't work** · **Plan changes** · **Policy notes** (if any). Plan changes from a retro go through **Replan mode** before the next delegation.

## Conventions coverage (source-editing plans)

Implementers need **repo conventions** and **code quality**, not only task paths. During **Before writing**, check `<project-root>/.agents/skills/project-best-practices/SKILL.md`. When it exists, list it in **Context references** together with the task-relevant `references/<topic>.md` files and the sibling skills its router names for the plan's task types; note task IDs per ref in the Purpose column when helpful. Source-editing plans call out the **code** user rule in **Fresh chat handoff**. `check-plan` E1–E4 verify this.

## Out-of-band completion

When work finishes outside sequential-implementation:

1. Mark task `✅` in **Phases** + task file `**Status:**`.
2. **Remove** the ID from **Implementation order** (no "skip" comments).
3. Update **Context references** purposes; backfill per **Plan update workflow** step 1 when the plan lacks the Goal section or Decisions columns; revise open tasks if outcomes changed.
4. Run the audit.

## Plan update workflow (extend / re-sync)

1. Run the **Supervisor recommendation** and the **Brief entry gate**, then read the current plan end-to-end. Backfill a missing **Goals and non-goals** section and missing Decisions columns from the approved brief (**Required plan structure**): copy its main goals and non-goals, never invent them. Existing plan Decision IDs and every task's Decisions reference are kept, never renumbered. Each brief decision-log row that no plan row carries as its **Brief ref** is added as a plan row with a fresh unused ID and that Brief ref. An existing plan row with no brief counterpart is asked to the user; the answer is recorded in the brief's decision log, then the row's **Brief ref** is set, never assigned silently. A Reason that neither the brief nor the plan gives is asked, not filled in.
2. Add phase/task rows in **Phases**; create `.local/<slug>/tasks/<id>.md` for each task (see **Authoring tasks**); add new cross-task choices to **Decisions**, classifying each first: key-impact ones go through the consulted tier the supervisor proposed and the user confirmed, then are asked first; significant non-key ones get a `staff` proposal the user approves or amends; technical details beyond `senior` competence get a binding `staff` decision; ordinary implementation details are recorded as `advised` in the brief. Record classification, consultation and any override in the brief log and the **Decisions** row.
3. Add scout tasks where new work depends on discovery.
4. Append **only new open IDs** to **Implementation order**.
5. Update **Progress summary**, header `(next: …)`, **Context references**, **Fresh chat handoff** for the new next task.
6. Parity/migration: add scoreboard or invocation spec inline, or link `improve-parity`.
7. Bump `version` once per audit cycle and `last_updated` if structure changed materially (**Version bump** under **Plan maintenance**); run the audit.

## Replan mode

Triggered when `sequential-implementation` reports a plan issue (task ID, what failed or does not fit). Run the **Supervisor recommendation** and the **Brief entry gate** first. The supervisor (recommended `senior`, soft fallback with consultations still required) delegates to `senior` through Base **Execution backend selection** with this skill, `check-plan`'s SKILL.md path, the plan path, the issue report and, when the replan follows an audit, the `check-plan` Findings rows it must fix: every fail row, plus any warn rows queued from earlier audits (**Triage** in `check-plan`). The replan agent first backfills any missing **Goals and non-goals** section or Decisions columns from the brief (**Plan update workflow** step 1), then assesses the problematic task and its impact on the following tasks, and may edit the plan within these limits:

- Edits only tasks **not yet done**. Completed tasks are never rewritten; add a corrective task instead.
- Stays within the brief's main goals and non-goals and the plan's original scope; a goal refinement returns to the brief (`propose-plan` Step 1. Main goal, refined with `staff` together with the user).
- Does not reverse any Decisions row, whatever its Source; reversing one needs the user.
- Does not assign `principal` without recorded user approval.
- Settles no key-impact or significant non-key choice: such a question returns to the brief (**Design-complete gate**) before the plan is edited — key through the `principal` or `staff` consultation the supervisor proposed and the user confirmed, significant through a `staff` proposal the user approves or amends in consultation with `staff`. A technical detail beyond `senior` competence it cannot settle returns as `needs upgrade: staff - <reason>` for a binding `staff` decision (recorded as `advised`, subject to a recorded user override); any other implementation detail it cannot settle likewise returns as `needs upgrade: staff - <reason>` (**Brief entry gate**). The replan agent classifies with its proposal; the supervisor's classification governs.
- Appends a **Change log** entry: date, task IDs, what changed, why, and the classification, consultation and any override behind a new or changed decision.

A goal or scope change, or a key-impact or significant non-key choice, returns to the brief (**Design-complete gate**); other changes beyond these limits (reversing any Decisions row, an unapproved `principal` assignment, rewriting completed work) need user approval via `{{tool:ask-user}}` before the plan is edited; the agent returns it as a question. Upgrades within `junior` through `senior` need no extra user approval: select the lowest fitting tier and update the recorded **Agent** before execution. Existing recorded `principal` approval persists when it covers the assignment.

The replan agent fixes every row it receives in one pass: it works through the whole list, never stops after the first fix, and reports any row it could not fix with the reason (a row that needs user approval is returned as a question). After editing, the agent reports what changed, finding by finding, and returns. It does not run the `check-plan` audit, delegate to any auditor, or wait for a verdict. The supervisor runs the audit (Workflow step 7) in the foreground so `sequential-implementation` can resume on `READY`.

## Before writing (new plan)

1. Confirm **project root** (git root).
2. Read the approved brief at `.local/<slug>/brief.md` (**Brief entry gate**); gather only the constraints and success criteria it does not settle. Its goals and non-goals and decisions are locked.
3. Separate task details from durable knowledge (**documentation** skill).
4. Confirm external-environment requests (**External environment boundary**).

## External environment boundary (mandatory)

No tasks mutating GitHub, remote deploy, hosted datasets, etc. unless the user **explicitly** asked **or** plan § **Autonomy & authorization** pre-approves them (e.g. a hosted-CMS import). Prefer **Operator handoff** + runbook when autonomy is silent.

## Plan directory layout (mandatory)

**Every plan gets a dedicated support folder; the entry point stays at `.local/` root.** Task IDs live only inside that folder so they never collide across plans.

```
.local/
  <slug>-plan.md           # Main plan — sole entry point for sequential-implementation
  <slug>/
    brief.md                # Approved plan brief from propose-plan (required)
    architecture.md         # Target layout, inventory (optional)
    notes/                  # Scout findings and analysis recommendations
      <name>.md
    tasks/
      1.1.md
```

| Content | Path |
|---------|------|
| Main plan (lean **entry point**: phases, task index, decisions, progress) | `.local/<slug>-plan.md` — slug is short kebab-case (e.g. `date-input-migration`) |
| Approved plan brief from `propose-plan` (required entry gate) | `.local/<slug>/brief.md` |
| Task files | `.local/<slug>/tasks/<task-id>.md` — **never** a repo-wide `.local/tasks/` |
| Scout findings, analysis recommendations | `.local/<slug>/notes/<name>.md` |
| Initiative reference (design targets, runbooks) | `.local/<slug>/architecture.md`, … |
| Long-term agent knowledge (stable architecture, conventions) | `.context/` (+ `index.md`) |
| Long-term human docs | `docs/` (+ `README.md`) |

Follow the **`documentation`** skill. Link tasks from the plan as `[1.1.md](<slug>/tasks/1.1.md)`. Legacy plans with `plan.md` inside `<slug>/` or flat `.local/tasks/`: migrate when touching them. Create `.local/<slug>/` with `tasks/` and `notes/` when authoring; write `.local/<slug>-plan.md` last; add `.local/` to `.gitignore` when not already ignored.

**Content placement:** the plan or task file holds only what the executor needs for that task. Cross-task choices → the plan's **Decisions** section; discovery output → `notes/`; stable conventions → `.context/`; durable human reference → `docs/`.

## Authoring tasks

**Task size.** A task is one outcome a reviewer can sign off, finishable in one delegation to its Agent, with one primary verification. `check-plan` C1–C8 define the bar (including scope and acceptance limits); they are not restated here. To get there:

- **Split** by vertical slice and by dependency: schema, React UI, CMS seed and visual parity are separate tasks; phase umbrellas ("implement footer", "fix checkout parity"), research + fix in one ID and global shared refactor + feature work (unless § **Scope boundary** pre-approves) are always split.
- **Keep together:** one vertical slice (data query → normalize → props → component); token palette + style map for one surface; cleanup/deletion search + build for one retirement manifest. Content changes in a hosted environment stay separate from code layout.
- **Size by test scope too:** one single-scope test (typically ≤10–15 cases, parametrized cases of one behavior counting as one scope) fully pins the result; needing a second scope or distinctly more cases means split via **Splitting procedure** before assigning the Agent.
- A task states what it delivers and how to check it, not how to build it. Do not pre-write file-by-file change lists; the executing supervisor derives them from the task, **Decisions** and notes.
- **Splitting procedure:** add rows in **Phases** (+ task files); move scope and acceptance from the oversized task and tighten **Out of scope** on each; insert new IDs in **Implementation order** in dependency order; update **Fresh chat handoff** `(next: …)` and **Context references**.

**Decisions.** Put a choice in `## Decisions` (ID `D1`, `D2`, …) when more than one task depends on it or when getting it wrong breaks a later task: interfaces and signatures, data shapes, ordering, naming, placement. A choice local to one task stays in that task's Scope. Never leave a design choice for the executor to make: settle it in **Decisions**, or in the brief, or ask the user in a batched authoring round — not as a per-task execution gate unless it truly blocks only that task. A choice found while authoring is classified by the supervisor first and recorded in the brief first (**Brief entry gate**): key-impact through the user-confirmed `principal`/`staff` consultation and then asked; significant non-key through a `staff` proposal the user approves or amends; technical beyond `senior` competence through a binding `staff` decision recorded as `advised` (subject to a recorded user override); any other implementation detail recorded there as `advised`. Judge data-structure and implementation-option choices — in authoring and when splitting tasks — against the standing clean-solution goal: prefer flows, processes and structures as intended in the tools, helpers, libraries and applications used or newly implemented, and give a choice that fights intended design explicit justification in its **Decisions** Reason (recorded in the brief first, per **Brief entry gate**), never a silent workaround. Tasks cite decisions by ID.

**Coverage.** Tasks cover every in-scope item of the brief (success criteria and each aspect's **Design by aspect** section) and every related issue that scouts or authoring find, as the **Completeness checklist** of `propose-plan` requires. Nothing related is deferred: an uncovered related issue gets tasks, and a Decisions row when it makes a cross-task choice (recorded in the brief first, per **Brief entry gate**). Only an issue completely unrelated to the main goal and scope is left out of the tasks; it must already be a non-goal with its reason in the approved brief, and the plan's **Goals and non-goals** copies it. An issue not yet listed there goes to the batched round (**Design-complete gate**), never into the brief or the plan on the author's own decision.

**Scout tasks.** When later work depends on discovery (inventory, gap analysis, API survey), add a report-only scout task (lowest tier per the task-to-tier mapping) whose `Notes out` is a file under `notes/`, and have the later tasks list it in `Notes in`. Place the scout earlier in **Implementation order**. A scout task never also implements. Discovery done while authoring goes to `notes/` too, and tasks reference it in `Notes in`.

**Evidence for repo claims.** A task statement about current code or config cites its source: a scout note under `notes/` or a `path:line` citation (`path:start-end` for a range). A claim with no source is not written as plan text; it becomes a scout task whose **Notes out** settles it, and the task that needs it lists that note in **Notes in**. `check-plan` B9 checks citation format and that each cited file and line exists; whether each claim is cited at all is a judgement check there. A Scope line that names a file the task creates carries `Target (task <id>)` (B8).

**Agents.** Each implementation task has an **Agent** in the **Phases** table: the lowest tier from `junior` through `senior` whose scope fits, per the task-to-tier mapping in **base**; no user approval needed. Record each Agent against the concrete decision the task as written leaves open and its tier-scope trigger. Use `staff` or `principal` only for tasks whose sole deliverable is a recommendation or analysis (not product changes); **`sequential-implementation`** spawns that tier **directly** with **Advisory spawn authorization**. If a task needs advisory depth beyond `senior` after splitting, honor applicable recorded approval for `principal`; otherwise ask the user with `{{tool:ask-user}}` (see **User-facing wording**): propose `principal` with a brief justification that cites one criterion from the task-to-tier mapping. Size or breadth is never a justification; split further instead. Once agreed, write the Agent into the task row **and** a row in `## Agent approvals`. If the user declines, keep `standard` or `senior` (or lower) and split further. At run time the executing supervisor who writes the spec may adjust the recorded Agent down or up to the lowest fitting tier (`junior`–`senior` without approval; `principal` only with recorded approval) and update the record before delegating.

## Required plan structure

Beside the `**Project root:**` line, add the optional `**Secondary roots:**` line only when a task's Scope paths name files in another repository. Its format is defined once in `check-plan` § B — Linked artifacts (**Secondary roots line**), and B8 resolves Scope paths against it. Omit the line otherwise.

```markdown
---
plan: true
version: 1
status: ready | in_progress | complete
last_updated: YYYY-MM-DD
---

# <Title>

**Status:** … · **Last updated:** YYYY-MM-DD (next: **<open-task-id>**)

**Project root:** `/absolute/path/to/repo`

## Goals and non-goals

The brief's main goals, copied verbatim from its `## Main goals and non-goals`: the main goal (one sentence), the standing clean-solution goal, and non-goals. The brief wins on any difference. Every task serves these goals and delivers no non-goal; its data-structure and implementation-option choices fit the intended design or carry explicit justification in the cited **Decisions** Reason (check-plan A18, G5).

## Progress summary
…

## Context references

Complete manifest — every file to consult during this initiative. Group by kind; **omit nothing** an implementer would need from a prior chat.

| File | Purpose |
|------|---------|
| `.local/<slug>-plan.md` | Main plan (entry point for sequential-implementation) |
| `.local/<slug>/brief.md` | Approved plan brief from propose-plan; main goals, non-goals, locked decisions and rationale |
| `.local/<slug>/architecture.md` | Target layout, file inventory, retirement manifest |
| `.local/<slug>/notes/<name>.md` | Scout findings and analysis recommendations (list every note) |
| `.local/<slug>/tasks/<id>.md` | Per-task files (list every task file) |
| `.agents/skills/project-best-practices/SKILL.md` | Mandatory when present under project root |
| `.agents/skills/project-best-practices/references/*.md` | Task-relevant refs |
| *sibling skills named by project-best-practices* | Per task type, when the plan has such tasks |
| *convention / docs paths* | Canonical spec — note **target** vs **current** if code lags |

Use accurate purpose text (date, "target architecture", "legacy — replace in task X"). A file that a task will create starts its purpose with `Target (task <id>):`; check-plan skips it while the file is missing and warns only when that task is next open (B7).

## Decisions

Cross-task decisions (interfaces, data shapes, ordering, naming, security, performance, UX). Tasks reference these by ID. Every decision-log row of the approved brief appears here, copied word for word (Decision, Reason and Source, with Source values as in `propose-plan`), and each row names its brief ID in **Brief ref**. A choice made while authoring is recorded in the brief's decision log first (**Brief entry gate**), then appears here the same way. The Reason carries the supervisor's classification (key, significant non-key, technical beyond `senior` competence, or implementation detail), the tier consulted (`staff` or `principal`, with user confirmation for a key decision's tier), and any user override of a binding `staff` technical decision with its rationale; Source is `user` for key, significant non-key and overridden decisions, `advised` for ordinary details and binding technical decisions not overridden.

| ID | Decision | Reason | Source | Brief ref | Affects |
|----|----------|--------|--------|-----------|---------|
| D1 | … | … | user | D2 | 1.2, 2.1 |
| D2 | … | … | advised | D4 | 2.1 |

## Implementation order

1. `2.1`   ← open tasks only; re-sync removes ✅ IDs

## Phases

### Phase 1 — <name>

| Task ID | Summary | Agent | Status | Details |
|---------|---------|-------|--------|---------|
| 1.1 | One-line outcome | senior | ⬜ | [1.1.md](<slug>/tasks/1.1.md) |

`Decisions`, `Notes in` and `Notes out` of each task live in its task file; every open task has one (its `Decisions` line is required), so Details `—` only for a complete or superseded task. Status values: `⬜`, `🔄`, `✅ Complete`, `⏸ Blocked`, `🚫 Superseded` (kept in **Phases**, never in **Implementation order**).

### Phase 2 — <name>

…

## Agent approvals

Only for tasks whose Agent is `principal`; omit rows otherwise. Each justification cites a criterion from the task-to-tier mapping, never size.

| Task ID | Agent | Justification | Agreed by user |
|---------|-------|---------------|----------------|
| 2.4 | principal | … | YYYY-MM-DD |

## Open questions

| Question | Owner | Blocks |
|----------|-------|--------|
| … | user | — |

Blocks lists only task IDs that are `⏸` pending the answer, otherwise `—`. Author at most a few rows; prefer **Decisions**, `notes/`, or batched authoring questions over a large blocking table. Do not use **Open questions** for non-blocking curiosity.

## Operator handoff (not plan tasks)

Manual steps that are **not** plan tasks: deploy, credentials, one-off external console work, or other milestones execution cannot perform under **Autonomy & authorization** or **External environment boundary**. Group compatible milestones; justify each unavoidable gate in its gate row **Purpose** by the authority, access or unresolved product/policy decision that fails the **instructions** **Classification test** — a step that passes it (local build, hash, read-only check) is **B**, not an operator step, unless the recorded justification names an authority or independence value only the operator's run provides (waivable by the user at runtime; see **Gate budget (authoring)**). Write runbooks so operator steps (**A** / **C**) are numbered with fenced shell commands; separate **agent verification (B)** (read-only checks the executor runs after operator **A**) — see **instructions** **Staged gate relay**. State the user may report outcomes in chat and the executor updates the plan and gate evidence. Do not duplicate **Phases** tasks; do not instruct the user to edit the plan for progress or **Agent approvals**.

## Operator gates (execution gates)

When the initiative has operator-run verification or migration milestones, maintain a **gate catalog** the executor can relay without chat history:

- **Required:** link `.local/<slug>/gates.md` (or equivalent) in **Context references** and summarize gates in **Operator handoff**.
- **One row per grouped gate session** (not one row per legacy research spike unless it is a separate operator day).

| Column | Content |
| --- | --- |
| **Title** | Plain-language name (primary label everywhere in chat) |
| **Code** | Short tag optional (e.g. OP-VERIFY-HARNESS) — never the only label |
| **Place in flow** | Strategic phase / after which agent milestone |
| **Purpose** | What it proves; why not an agent task |
| **Runbook / script** | Path; prefer automated scripts + `ictl exec` |
| **Record in** | `notes/gate-results.md` section heading |
| **Unblocks** | Agent milestones by **title** (optional id in brackets) |
| **Status** | recorded / not recorded / N/A |

Capability confirmations needed before building scripts belong **in the same phase** as the script task (minimal smoke, non-critical resources, documented in the gate row). Avoid throwaway cloud users or new buckets unless the row explains **what** and **why**.

Each runbook linked from **Runbook / script** must pass **check-plan** **Operator runbook steps** [F10]: numbered operator commands the executor can paste into chat on first gate pause.

…

## Change log

Replans only (see **Replan mode**). A row whose change a later row reverses or replaces gets `Superseded by <date>` appended to its Change cell (check-plan A16).

| Date | Task IDs | Change | Why |
|------|----------|--------|-----|

## Plan maintenance
…

### After each task

1. Set the task row in **Phases** to `✅ Complete` (or `⏸ Blocked` with reason).
2. If the task has a linked task file, update its `**Status:**` line to match.
3. Recompute **Progress summary** phase rows (`✅` all complete; `🔄` any in progress; `⬜` otherwise).
4. Update header `**Last updated:**` and frontmatter `last_updated` (today's date).
5. Set frontmatter `status: in_progress` on first completed task; `status: complete` when all tasks are `✅`.
6. Resolve or add **Open questions** if the task surfaced new blockers or decisions.
7. Add newly created files (including notes) that future tasks need to **Context references** immediately.

### During execution

- Do **not** start the next task until the plan is updated.
- Subagents do **not** edit the plan — the supervisor does.
- Prefer updating the plan over leaving progress in chat only.
- A plan issue (task cannot be done as written, wrong order, missing decision) goes back through **Replan mode**; do not patch around it in the task prompt.

### Version bump (once per audit cycle)

Frontmatter `version` moves once per audit cycle, not once per edit. A cycle is the edits made since the previous audit plus the audit that closes them (**Full**, **Delta** or final **Full** in `check-plan` § Audit modes). Apply the bump once, before that audit runs, and set `last_updated` in the same edit. Further edits in the same cycle do not bump again. Task status changes update `last_updated` only (**After each task**).

### Plan progress delegation

When the supervisor delegates plan bookkeeping to an agent, the plan must name the anchored paths so executors never workspace-search for `tasks/<id>.md`:

- **Plan path:** `<project-root>/.local/<slug>-plan.md`
- **Plan directory (allowed writes):** `<project-root>/.local/<slug>/` (plan file may live one level up at `.local/<slug>-plan.md`)
- **Forbidden:** no parent-directory or multi-repo search for task ids; copy the **Plan progress prompt** from `sequential-implementation` **Progress tracking**
- **Fresh chat handoff:** repeat **Project root** and **Plan path**; warn that numeric task ids collide across open repos (e.g. another plan's `3.1` in a sibling folder)

### Fresh chat handoff

**Single entry point:**

{{tool:skill-prefix}}sequential-implementation <project-root>/.local/<slug>-plan.md

1. **Project root:** …
2. Read this plan (Goals and non-goals, Progress summary, Decisions, Context references, scoreboard if any).
3. Load `.agents/skills/project-best-practices/SKILL.md` when under `.agents/`; open task-relevant `references/` from Context references.
4. Apply **code** user rule for source-editing tasks — run its checklist before marking each task done.
5. Load initiative refs (brief, architecture) from Context references.
6. **Next task:** <task title> [<id>] — open `.local/<slug>/tasks/<id>.md`.
7. Load task-specific skills listed in the task or phase (e.g. `{{path:skills}}/improve-parity/SKILL.md`, sibling skills named by project-best-practices).
8. For each task, write its spec from the task, the goals and non-goals, the **Decisions** it cites (with their Reason) and its `Notes in`; delegate to its **Agent** with **Conventions** (project-best-practices + **code** rule) + plan **Authorization** when § Autonomy present; supervisor updates plan after each task.
9. **Continue autonomously** through **Implementation order**; pause only on plan § **User escalation required**, a missing `principal` approval or other user-dependent blocker; repair plan issues automatically via **Replan mode** — not after each phase or task by default.
10. When pausing for user action, relay per **User-facing wording** and **instructions** **Staged gate relay** (operator **A** → agent **B** → operator **C**): **User actions**, **Operator gate relay**, **User-reported results**.
11. When **next** is operator-only: send **A** first, not the full runbook — user does not need to ask for step-by-step instructions.
12. Prerequisites: …
```

Adjust steps for the initiative; **never** omit the single entry point or next task ID.

## Task file template (`.local/<slug>/tasks/<task-id>.md`)

```markdown
**Status:** ⬜

## Goal

One paragraph — one concrete outcome, and which part of the plan's main goals it serves.

## Scope

- Areas: expected files or directories; a file the task creates is marked `Target (task <id>)` on its line
- In scope: …
- Out of scope: … (include boundaries vs adjacent tasks when paths may overlap)

## References

- Decisions: D1, D3
- Depends on: <earlier task IDs> (optional; omit when none)
- Notes in: `../notes/<name>.md` (existing, or produced by an earlier task's Notes out)
- Notes out: `../notes/<name>.md` (scout and analysis tasks only)

## Docs impact

Updated doc paths, or **N/A** with reason when **`documentation`** **When not to write files** applies (omit when the task is docs-only).

## Acceptance

- [ ] … (all serving the goal)

## Verification

Exact command or manual check and its expected result (e.g. the package's test command passes, lint clean, or visual check).

## Context

- Plan: `../../<slug>-plan.md`
- Background: `../architecture.md`, `../brief.md`, or `../../.context/…` (long-term only)
```

Omit Notes lines that have no entries. The `Decisions` line is required on every task. It holds IDs only (comma-separated, from the plan's **Decisions** section, for each Decision the task implements, touches or must not violate: interfaces, data shapes, ordering, naming, security, performance, UX), or `none` plus a one-line reason. check-plan parses it and rejects any other text, such as a reason after the IDs. Each cited Decision has an **Acceptance** item that fails if the task contradicts it, or a one-line reason it is not testable at task level (covered by final review; check-plan C19). User-facing UI tasks: executor runs **`internal-ux-pass`** before the first product edit (see **`sequential-implementation`**).

## Workflow (new plan)

1. Run the **Supervisor recommendation** and the **Brief entry gate**; confirm project root and read `check-plan`'s SKILL.md.
2. Check `project-best-practices`; map open work to **Conventions coverage** refs.
3. Delegate to scouts by area at the lowest tier per the task-to-tier mapping; each writes only its own notes file under `.local/<slug>/notes/` (named in its authorization block) and returns a short summary.
4. Delegate to the `senior` author (see **Execution**) with the notes and brief: it drafts phases, small tasks, **Decisions**, scout tasks and Agents (lowest fitting tier per the task-to-tier mapping), returns proposals for any `principal` Agent, returns key-impact and significant non-key questions the brief does not settle with its proposed classification, and `needs upgrade: staff` for non-key decisions and implementation details it cannot settle. The supervisor classifies each returned choice, proposes the consulted tier for key decisions subject to user confirmation, and spawns the consultations under the **Planning-process exception**.
5. Relay questions, proposed consulted tiers, binding `staff` technical decisions (for a possible override) and Agent proposals in one batched `{{tool:ask-user}}` round per pass (see **User-facing wording** and **Design-complete gate**); record key-impact and significant non-key answers (Source `user`), binding technical decisions (as `advised`, or `user` when overridden) and other `staff` judgements in the brief's decision log (`junior`) with each row's classification and consultation, agreed Agents in the task rows and **Agent approvals**; delegate to the author again with the answers.
6. The author creates `.local/<slug>/` (`tasks/`, `notes/`), the task files, then `.local/<slug>-plan.md` last.
7. **Audit** (`check-plan` § Audit modes):
   - The first audit is **Full**: delegate to `senior` through Base **Execution backend selection** as a read-only auditor given `{{path:skills}}/check-plan/SKILL.md` and the plan path; it returns the `check-plan` report.
   - Each later audit is **Delta**: give the auditor the previous Findings table and the touched IDs. A change to the brief, **Goals and non-goals**, **Phases** or **Implementation order** makes the next audit **Full** instead.
   - Fail rows go back to the author (or to **Replan mode**) in one pass; warn rows queue for the next replan pass and never block `READY`.
   - `READY` needs one final **Full** audit with no fail rows; run it before `status: ready`.
   - Record a finding type that recurs across audits in `check-plan` § Rule log.
   - **Iteration cap:** after two consecutive `NOT READY` audits of the same plan, stop looping. If a remaining fail row behind the loop turns on a key decision, the supervisor first proposes `principal` versus `staff` for it subject to user confirmation; the supervisor then spawns a `staff` design review of the design questions behind the remaining fail rows (advisory, under the **Planning-process exception**; the spawn brief carries only the general issue and hypotheses, per the base rule's advisory orchestrator brief), then one consolidated replan (**Replan mode**) that takes those fail rows and the review together. Audit again; if still `NOT READY`, stop and report the remaining fail rows, with their user-dependent questions, to the user.
   - If the same failure recurs unchanged with no progress, stop and explain the blocker rather than looping; ask only for genuinely user-dependent decisions or authorization.
8. Tell the user the plan path and `{{tool:skill-prefix}}sequential-implementation <plan-path>` for a fresh chat.

## Authoring rules

1. **Task IDs:** `<phase>.<sequence>` (e.g. `2.3`), unique across the plan; phases are labels, never umbrella tasks.
2. **Small tasks:** one delegation per task, at the lowest tier whose scope fits; `principal` only with a recorded approval — see **Authoring tasks**.
3. **Implementation order = open tasks only** — re-sync when tasks complete.
4. **Progress:** the plan owns the summary table and per-task status columns (single source of truth).
5. **Lean plan:** the plan is the **index**; cross-task choices live in **Decisions**, discovery in `notes/`; never orphan detail outside **Context references** or task links.
6. **Self-contained:** **Context references** enumerates all files for a fresh chat; **Plan maintenance** keeps progress current; **Fresh chat handoff** is required.
7. **Operator gates:** maintain `gates.md` (or equivalent) per **Operator gates**; group operator sessions; title-first unblocks; chat is source of truth for recorded pass/fail; runbooks satisfy **Operator runbook steps** [F10].
8. **External environments:** no PR/deploy/import/hosting/commit tasks by default (not even "ship"/"done" phases); hand off to the user in the runbook text and use local verify. Exceptions per **External environment boundary**.
9. **Re-sync before handoff:** if conventions or docs changed after drafting, update the plan and re-run the audit.
10. **Ready gate:** `status: ready` only after the audit returns `READY`.
11. **Conventions coverage:** source-editing plans list project-best-practices (+ task-relevant references and the sibling skills its router names) and the **code** user rule in **Fresh chat handoff**.
12. **Gate budget:** follow **Gate budget (authoring)**; prefer autonomy and **Decisions** over execution-time pauses; order tasks within true dependencies so unavoidable user/operator gates cluster and separate pause episodes are minimized.
13. **Open questions:** minimize rows and blocked surface; resolve at authoring when scouts or the brief can settle them.
14. **User plan edits:** execution never requires the user to edit plan or task files; the supervisor updates the plan from chat per **User-facing wording**.
15. **Per-phase self-check:** after each phase the author writes, it runs `python3 -I {{path:skills}}/check-plan/scripts/check_plan_mechanical.py <plan-path>` and checks each task it wrote or changed against `check-plan` § Author per-task checklist, then fixes every miss before writing the next phase. The full audit (Workflow step 7) remains the readiness gate.

## Do not

- Put task files in a shared `.local/tasks/`, or the main plan inside `.local/<slug>/`.
- Duplicate `check-plan`'s checklist in the plan or in this skill; mark ready without a `READY` audit.
- Assign `principal` without a recorded user approval, or rewrite a completed task during a replan.
- Leave a design choice for the executor, or a cross-task choice outside **Decisions**.
- Author plan text from a brief that is not `approved`, or skip a required decision consultation because the supervisor is not `senior` (the soft fallback keeps consultations required), or stop solely because the supervisor is not `senior` or not on a judgement tier.
- Settle a key-impact or significant non-key choice, or a contradiction with the brief's goal, non-goals or any Decisions row, whatever its Source, without its consultation and asking the user (for a key decision, without the user having confirmed the supervisor's proposed consulted tier first).
- Ask the user to choose an ordinary implementation detail or a technical detail beyond `senior` competence as if it were only advisory, instead of recording the dominant direction or the binding `staff` decision (subject to a recorded user override); or settle a detail that needs a second opinion without staff judgement.
- Defer or drop a related issue (**Coverage** in **Authoring tasks**).
- Merge investigation and implementation; put discovery in a task body instead of a scout task with `Notes out`.
- Leave `✅ Complete` IDs in **Implementation order**, or a handoff saying "start at 1.1" when only `8.1` is open.
- Leave implementation-relevant files unlisted in **Context references**, or use "to update" purposes for finished work.
- Write tasks whose acceptance requires another open task — reorder or split.
- Require the user to edit plan or task files during execution, or to mirror **Implementation order** / task **Status** manually.
- Scatter micro-approvals across tasks when one **Decisions** row or one batched authoring question suffices.
- Add per-phase confirm tasks or optional approval rows for `junior`/`standard`/`senior` work.
- Structure **Fresh chat handoff** or tasks so execution must pause after each phase unless § **User escalation required** applies.
- Author operator runbooks as narrative-only without numbered, copy-paste command blocks (**Operator runbook steps** [F10]).
- Load **Open questions** with non-blocking items; use `notes/` or **Decisions** instead.
- Bump `version` per edit instead of per audit cycle (**Version bump**), or loop past two consecutive `NOT READY` audits without the **Iteration cap**.
- State a repo claim in task text without a citation or a scout note (**Evidence for repo claims**).
