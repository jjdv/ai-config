---
name: check-plan
description: Single owner of plan readiness rules, used by create-plan (authoring audit) and sequential-implementation (pre-flight). Verifies an implementation plan is handoff-ready for sequential-implementation in a fresh chat — structure, Goals and non-goals, Decisions columns and Change log sections, approved brief link and traceability (goal and decisions carried from the brief), open-only implementation order, linked task and note files, small tasks with acceptance checks and bounded scope, agents (principal user-agreed), autonomy/scope when claimed. Invoke with the plan file path. Read-only audit; use create-plan to fix gaps.
---

# Check plan

{{block:tool-note}}

**Delegation:** mandatory **base** rule is the single source of truth for execution backend selection, spawn policy, advisory authorization, tiers, levels, and scout behaviour; this skill does not restate it.

Answer: **Is this plan file a single entry point for `sequential-implementation` in a fresh chat?**

**Read-only.** Never edit the plan, task files or notes. Fixes belong to **`create-plan`**.

This skill owns the readiness checklist. `create-plan` reads it before authoring and runs it as an audit at the end; `sequential-implementation` runs it as pre-flight and starts only on `READY`. Callers pass this skill's SKILL.md path and the plan path to a read-only `senior` subagent through Base **Execution backend selection**; that subagent performs the audit and returns the report.

## Invocation

The user (or a calling skill) provides **one plan file path** (required):

```
{{tool:skill-prefix}}check-plan <plan-path>
```

Resolve the path relative to a workspace root when not absolute. If no path is given, ask once.

## Procedure

1. **Read** the plan file end-to-end.
2. **Resolve project root** from the `**Project root:**` line, or the parent of `.local/` if missing (flag fail). Validate the optional **Secondary roots** line defined in § B — Linked artifacts (flag fail for a non-absolute or missing directory).
3. **Run the mechanical script** `python3 -I scripts/check_plan_mechanical.py <plan-path>` (in this skill's directory; standard library only; when python3 or the script is unavailable, run the checks it covers by hand). It always scans the whole plan, in every audit mode. It prints `CHECK | LOCATION | MESSAGE` per finding and exits 1 when it prints a **fail** line (`PARSE` included) and 0 when it prints only **warn** lines (A15). It covers A2 (secondary roots), A5–A8, A15, A18, A19, A21, B1, B4, B8, B9, C3, C4, C5, C8, C9, C10, C11, C19 and `PARSE`. Each line is a finding to carry into the report, with its severity from its row in § Checklist and enriched with the check name and task or decision title before user-facing output. A `PARSE` line (a format it could not parse reliably) must be checked by hand.
4. **Run every other check** in § Checklist, within the scope of the audit mode (§ Audit modes), and **record every finding**. Verify on disk where applicable: open and read the linked files, do not assume. The § G — Approved brief (G1–G7) checks are manual: read the approved brief and compare it with the plan and tasks. The audit never stops at the first failing check: all checks run, over every task in scope, before the report is emitted.
5. **Emit report** (§ Output format) once, after all checks have run, with every finding in one table.
6. **Verdict:** `READY` only if every applicable check passes (zero **fail**). Warnings do not block `READY` but must be listed.

If `status: complete` and **Implementation order** is empty with every task done in the phase tables, the verdict is `COMPLETE` (nothing to run).

## Severity

- **fail**: a requirement is missing or violated and a fresh chat would stall, run the wrong task, run an unapproved agent, or run a task that cannot be verified. Blocks `READY`.
- **warn**: advisory quality issue that does not change what runs or how it is verified. Listed, never blocks.
- **skip**: not applicable (a conditional check whose condition is absent).

Every check below is **fail** unless its row says **warn**.

## Single-pass rule

One audit run reports **every** finding within its mode's scope (§ Audit modes). The report lists each finding as one row with the check title (optional ID in brackets), the location (plan line, or task title plus file path), what is wrong and the concrete fix. Findings are never split across runs: a run that reports only the first failing check, or only one task's problems while others have the same kind, is incomplete. A check that fails for several tasks produces one row per task and location. A re-run after fixes should find nothing that the earlier run could already have found in the same scope; a delta run does not re-audit untouched tasks, so only the final full audit (§ Audit modes) certifies the whole plan.

## Audit modes

| Mode | Scope | Used when |
| --- | --- | --- |
| **Full** | Every check over every task and every Decision | The first audit of a plan; any audit after a change to the brief, **Goals and non-goals**, **Phases** or **Implementation order** |
| **Delta** | The prior **Findings** rows (re-checked), the tasks and Decisions touched since the previous audit, and the mechanical script over the whole plan | Every audit after the first, until the final full audit |
| **Final full** | Same as **Full** | Once, before the verdict `READY`, after the last delta run has no fail findings |

**Delta input (from the caller):** the plan path; this SKILL.md path; the previous run's **Findings** table; and the list of touched IDs (tasks and Decisions edited, added, reordered or superseded since that run). The caller takes the list from the **Change log** rows written since that run and from its own edit record. A delta run whose input lacks the previous **Findings** table or the touched-ID list is not a delta run: it runs as full.

**Triage:** only **fail** findings trigger a replan. **Warn** findings are collected and handed to the next replan pass (`create-plan` § Replan mode); they never block `READY`.

**Delta report shape:** the output format in § Output format, with these additions. The header adds `**Mode:** full | delta | final full` and `**Touched IDs audited:** <list>` (delta runs only). A **Prior findings** table lists each previous finding as `resolved`, `open` or `changed`, with the evidence for that status. The **Checks** table marks checks outside the delta scope as `not in scope` rather than `skip`. The verdict `READY` is allowed only from a final full audit.

## User-facing wording

Name checks, findings, tasks, decisions and sections by title or short plain-language description in every user-facing report, including audit tables, locations and next-task handoffs. IDs may follow in brackets; they are never the sole subject. Keep machine IDs in plan tracking and raw script output internally; resolve them to meaningful names before presenting the report.

## Checklist

### A — Structure

| ID | Check | Pass when |
| --- | --- | --- |
| A1 | **Frontmatter** | `plan: true`, `version`, `status`, `last_updated` present |
| A2 | **Project root** | `**Project root:**` absolute path; directory exists; each **Secondary roots** entry (when the line is present) is an absolute existing directory (mechanical) |
| A3 | **Header next task** | `**Last updated:**` includes `(next: **<id>**)` matching first open task in **Implementation order**, or `(next: —)` / omitted only when plan `status: complete` |
| A4 | **Progress summary** | Table or equivalent with phases and status |
| A5 | **Phases** | At least one `### Phase N` with task table; every task has a unique `<phase>.<sequence>` ID |
| A6 | **Implementation order** | Section exists; lists **only** open task IDs, no `✅ Complete` or superseded IDs |
| A7 | **Phase table vs order** | Every ID in **Implementation order** appears in **Phases** with non-complete status (or ⏸ with documented block); completed tasks stay in **Phases** with `✅` |
| A8 | **Decisions section** | `## Decisions` exists holding cross-task decisions (interfaces, data shapes, ordering, naming) with IDs; it may be empty only if no task references a decision |
| A9 | **Change log section** | `## Change log` exists, recording replans (what changed, why); may be empty on a never-replanned plan |
| A10 | **Agent approvals table** | `## Agent approvals` exists with columns Task ID, Agent, Justification, Agreed by user (rows only for `principal` tasks; empty otherwise) |
| A11 | **Plan maintenance** | Section present with per-task update rules |
| A12 | **Fresh chat handoff** | `### Fresh chat handoff` (or equivalent) with numbered steps naming the next task by title (optional ID in brackets) and skills to load |
| A13 | **Single entry point** | Handoff includes the exact `{{tool:skill-prefix}}sequential-implementation <plan-path>` invocation matching this file |
| A14 | **Open questions** | Table present; **Blocks** column empty or only IDs that are truly ⏸ blocked |
| A15 | **Decision Affects** (**warn**) | Each Decision's **Affects** list names every open task whose task file or plan row cites that Decision; `all ...` wording covers every task. Superseded Decisions are skipped (mechanical) |
| A16 | **Superseded log rows** (**warn**) | A **Change log** row whose change a later row reverses or replaces is marked superseded (for example `Superseded by <date>` in its Change cell) |
| A17 | **Plan progress delegation** (**warn**) | **Plan maintenance** or **Fresh chat handoff** includes a **Plan progress delegation** line or template: anchored plan path, allowed writes limited to the plan directory (not ".local only" across repos), and the same **Forbidden** search rule as `sequential-implementation` |
| A18 | **Goals and non-goals** | `## Goals and non-goals` exists and is non-empty, holding the main goals and non-goals copied from the brief, including the standing clean-solution goal (verbatim match is G5) |
| A19 | **Decisions columns** | The `## Decisions` table header is exactly ID, Decision, Reason, Source, Brief ref, Affects; row contents are checked by G4 and G6 |
| A21 | **Retired references** | Open task summaries, open task file text and live **Decisions** rows (including their **Affects**) do not cite a superseded or retired task or Decision by ID; the history stays in **Change log** (mechanical) |

### B — Linked artifacts (verify on disk)

**Secondary roots line** (format defined here once; `create-plan` cites this section): an optional plan-level line beside the `**Project root:**` line, `**Secondary roots:** \`/abs/repo-a\`, \`/abs/repo-b\``. It lists backticked absolute paths separated by commas; each must be an existing directory. Declare a secondary root only when a task's Scope paths name files in another repository. Without the line only the project root is searched. B8 resolves each Scope path under the project root first, then under each secondary root in the order listed.

| ID | Check | Pass when |
| --- | --- | --- |
| B1 | **Context references** | Every linked path under project root **exists** (note installed-skill paths under the user home and sibling `../` repos as external, not failures) |
| B2 | **Context purposes** | No stale "to update in task X" for already-✅ work |
| B3 | **Initiative refs** | Files such as `brief.md` or `architecture.md` in the plan's directory exist when referenced |
| B4 | **Task files** | Every non-`—` Details link resolves to a readable `.md` under project root |
| B5 | **Task status sync** | Open tasks in order are not `✅ Complete` in the linked task file `**Status:**` |
| B6 | **Plan directory layout** | Entry point at `.local/<slug>-plan.md`; supporting files (task files, `notes/`, brief, architecture) in the plan's own `.local/<slug>/` directory, none in a shared flat `.local/tasks/` |
| B7 | **Target artifacts** | **warn** only: rows marked **Target (task)** whose file is missing while the task is next open |
| B8 | **Scope paths exist** (mechanical) | Every backticked path containing `/` in a task's **Scope** exists under the project root or under a declared secondary root (see the **Secondary roots line** above), or its Scope line carries `Target (task <id>)` naming a task that appears in **Phases** and creates that file. Bare file names and `../` paths are not checked mechanically; a Scope line that names one is checked by hand |
| B9 | **Evidence citations** | Every `path:line` or `path:start-end` citation in a task file resolves to a file under the project root (or beside the task file) that has those lines (mechanical). Every task statement about current code or config cites such a citation or a note in the plan's `notes/` folder; an uncited statement is replaced by a scout task whose **Notes out** carries the answer, never left as plan text (judgement) |

### C — Task contract and fit (each open task)

Read each open task (plan row and linked task file). A task is **small**: one outcome, bounded scope, one verification. It is not required to be a full spec; the executing supervisor writes the spec at run time from the task, the Decisions section and the notes. Fail the task's row if any criterion fails.

| ID | Check | Pass when |
| --- | --- | --- |
| C1 | **One outcome** | Summary is one concrete deliverable a reviewer can sign off; not joined by "and" across unrelated outcomes (tokens and layout and CMS and parity); its correct result is pinnable by one single-scope test (one command, one behavior/interface, one failure mode; parametrized cases of one behavior count as one scope), typically ≤10–15 test cases — needing a second scope or distinctly more cases means the task is oversized and must be split at the behavior boundary |
| C2 | **One session** | One delegation to its Agent, no planned follow-up delegation for the same ID |
| C3 | **Scope within 8 paths** | Scope lists expected files or areas, at most 8 primary paths, or one cohesive subsystem; not 3+ unrelated subsystems. Counted mechanically as distinct backticked paths in **Scope** |
| C4 | **Acceptance check** | Task has an acceptance check or verification command with its expected result (mechanical: an **Acceptance** list or **Verification** content exists) |
| C5 | **Acceptance cap** | At most 7 acceptance criteria, all serving the one outcome (mechanical: top-level list items under **Acceptance**) |
| C6 | **Single verify track** | One primary verification path, not independent parity, import and deploy tracks |
| C7 | **No investigate + build** | No task mixes spike, audit or gap analysis with implementation; analysis is a separate report-only ID that writes notes |
| C8 | **Sequenced deps only** | Depends only on earlier-sequenced tasks; acceptance does not require a later ID's work and does not overlap another open task. An optional `Depends on:` line in the task file lists task IDs or `none`; each ID appears in **Phases** and earlier in **Implementation order** (mechanical) |
| C9 | **Decision references** | Every open task's `Decisions` line (task file) lists the Decision IDs it implements, touches or must not violate, or `none` with a one-line reason; every listed ID exists in **Decisions**; design choices are not left to the executor (line presence and IDs are mechanical) |
| C10 | **Notes in** | Every `Notes in` entry refers to a note that exists on disk or is listed in the `Notes out` of an **earlier** task in **Implementation order** |
| C11 | **Notes out** | Every `Notes out` path lies in the plan's `notes/` folder; no scout or analysis task omits `Notes out` |
| C12 | **Agent field** | Every task row in **Phases** has an **Agent** value that follows the task-to-tier mapping (lowest tier that fits); for every Agent above `junior` the auditor can state the concrete remaining decision and its tier-scope trigger in one sentence (`junior`: mechanical/settled), otherwise fail toward sharpening the task or its **Decisions**, or splitting |
| C13 | **Agent approvals** | Every task with a `principal` Agent has a row in `## Agent approvals` with a user-agreed date and a justification citing a task-to-tier mapping criterion (highest-complexity bounded slice, critical high-impact choice among options, or hardest bounded root-cause diagnosis); a justification citing size or breadth alone fails; none are unapproved |
| C14 | **Blocked tasks** | Any ⏸ task has its reason in **Open questions** or the phase row, and is not listed in **Implementation order** ahead of its unblock |
| C15 | **Runnable next task** | At least one delegable open task passes C1–C19, or the plan is legitimately `complete` |
| C16 | **No contradictions** | No two statements contradict each other across **Decisions**, the plan's **Change log** and the task files (for example a Decision value that a task contradicts, a task acceptance that a later Change log row reversed, two tasks owning the same outcome with different values; a task or **Decisions** data-structure or implementation-option choice that fights intended design without explicit justification in the cited **Decisions** Reason (recorded in the brief first) contradicts the standing clean-solution goal); each contradiction is one finding naming both locations |
| C17 | **Acceptance commands verified** (**warn**) | Every command named in a task's **Acceptance** is run by that task's **Verification**, or is covered by the plan's verification gate that the task cites |
| C18 | **Docs acceptance** | Tasks with code or durable product impact include **Docs impact** (updated paths or **N/A** with reason per **`documentation`** **When not to write files**); pure docs-only tasks may omit **Docs impact** |
| C19 | **Decision acceptance** | Each Decision on a task's `Decisions` line has at least one **Acceptance** item that would fail if the task contradicted it, or a one-line reason it is not testable at task level (covered by final review). Mechanical part: the Decision ID appears in an Acceptance item or in a `Not testable at task level` line |

A vertical slice (one data query → props → UI path, tokens plus styles for one surface, a deletion sweep) is one outcome even across several files; unrelated packages or layers bundled without a single slice are not.

### Author per-task checklist

`create-plan` authors against this list: after each phase it writes, the author runs the mechanical script, then checks each task it wrote or changed against the items below and fixes every miss before the next phase. Each item restates the check IDs it cites; the IDs stay authoritative.

1. One outcome, one delegation, one primary verification path; result pinnable by one single-scope test (typically ≤10–15 cases), else split before proceeding (C1, C2, C6).
2. Scope names at most 8 distinct backticked paths; every path containing `/` exists under the project root or a declared secondary root, or its line carries `Target (task <id>)` naming a task in **Phases** that creates it (C3, B8).
3. Each statement about current code or config cites `path:line` or a note in `notes/`; an unverified statement becomes a scout task whose **Notes out** carries the answer (B9).
4. **Acceptance** has 1–7 top-level items, each of which would fail if the work were wrong; **Verification** names the expected result (C4, C5).
5. The `Decisions` line lists every Decision the task implements, touches or must not violate, or `none` with a reason; each listed Decision is cited by an Acceptance item or a `Not testable at task level` line (C9, C19).
6. The optional `Depends on:` line lists earlier-sequenced IDs only (C8).
7. **Goal** traces to a brief goal, success criterion or decision-log entry and serves no non-goal (G2, G3).
8. **Notes in** and **Notes out** resolve to files that exist or are produced by an earlier task (C10, C11).
9. Tasks with code or durable product impact carry **Docs impact** (C18).
10. The agent value follows the task-to-tier mapping; decision + trigger statable in one sentence above `junior`, per C12.
11. Open text cites no superseded or retired task or Decision ID (A21).

### D — Conditional (when the plan claims them)

| ID | Check | Pass when |
| --- | --- | --- |
| D1 | **Autonomy** | If the plan says "autonomous" or has auto-decisions: § **Autonomy & authorization** with pre-approved operations, auto-decisions, user escalation, and a delegation **Authorization** template |
| D2 | **Scope boundary** | If the plan changes shared or root configuration (root config files, theme, shared architecture) or a parity/migration plan touches theme or shared architecture: § **Scope boundary** with domain vs global paths. **fail** when such a plan has no § **Scope boundary** (never downgraded to a warning) |
| D3 | **Plan lineage** | If a banner says "continues in child plan": parent `status: complete`, child path exists and is linked |
| D4 | **Operator handoff** | Commit, deploy, import and other external steps are in **Operator handoff** or pre-approved in § Autonomy; no task mutates a remote environment otherwise |
| D5 | **Scoreboard / parity** | If parity plan: baseline scoreboard or link to audit file; `improve-parity` in handoff or context when verify tasks exist |
| D6 | **Target vs code** | If target docs differ from current code: banner under the title marks **target** vs **current**, and canonical specs are in **Context references** |

### F — User work and execution gates (mandatory)

Inspect existing task files, handoffs, maintenance, approvals, open questions and authorization sections; no additional plan section is required.

| ID | Check | Pass when |
| --- | --- | --- |
| F1 | **Executor-owned bookkeeping** | The executor owns plan and task-file updates, approvals, questions and status; the user may report answers and manual outcomes in chat only, with no duplicated file edits |
| F2 | **Justified manual gates** | Each **A**/**C** step fails the **instructions** **Classification test** (needs secrets, live-prod access, an irreversible external effect, or a human-only UI/approval) and its gate row **Purpose** records the concrete authority, access or unresolved product/policy reason, including any independence or attestation value only the operator's run provides; steps that pass the test (local builds, hashing, read-only verification, diffs, local scripts without secrets) are **B** executor work — assigning them to the operator without that recorded justification fails, even when the runbook lists them under an operator heading; no redundant phase confirmations or approvals for `junior` through `senior` execution tiers |
| F3 | **Grouped user inputs** | Independent questions knowable together are collected in one round and compatible manual milestones are grouped; dependent questions or authorization boundaries are not collapsed; safe independent work may continue within sequencing and dependency limits while required input is pending |
| F4 | **Persistent authorization** | Handoffs honor recorded approvals and confirmed scope, including specific shared paths and actions; only scope expansion, unapproved shared changes or genuinely unresolved decisions require renewed input |
| F5 | **Title-first handoff** | User-facing instructions, reports and next-task handoffs name tasks, decisions, **gates**, and checks by title or short description, with IDs or gate codes only optional bracketed references |
| F6 | **Gate catalog** | Plans with operator milestones link `gates.md` (or equivalent) in **Context references**; catalog lists each grouped gate with **Title**, **Place in flow**, **Purpose**, **Record in**, and **Unblocks** (unblocks use titles, not id-only lists) |
| F7 | **Grouped gates** | No duplicate gate codes scattered as many separate operator days without a grouped row; capability smokes live in the same phase as the script they unblock (not a distant UG*-only phase) |
| F8 | **Chat gate relay** | **Operator handoff** or **Fresh chat handoff** states that gate outcomes are pasted in chat and the executor updates `gate-results.md` — user is not sent to edit gate files alone |
| F9 | **Gate ⏸ labels** (**warn**) | Phase rows or **Implementation order** that block on a gate name the gate by **title** in the ⏸ text (code in brackets optional), not code-only (e.g. not `⏸ UG8` alone) |
| F10 | **Operator runbook steps** | When **Fresh chat handoff**, **Operator handoff**, **Open questions**, or the gate catalog shows the next milestone is an operator gate (or agent tasks are ⏸ until a gate is recorded): the linked runbook (or **Operator handoff** itself) contains numbered, runnable shell steps with enough path context to execute without opening the plan — numbered operator steps cover only **A**/**C** steps that fail the **instructions** **Classification test**; **B** steps belong under an Agent verification section, not in the numbered operator list. **Warn** when the handoff only says "run runbook X" with no command summary; **fail** when the runbook exists but has no numbered command blocks in Pre-steps / §1–§3 (or equivalent) |

### E — Project conventions (conditional)

| ID | Check | Pass when |
| --- | --- | --- |
| E1 | **project-best-practices** | If `<project-root>/.agents/skills/project-best-practices/SKILL.md` exists: listed in **Context references**, and **Fresh chat handoff** mentions it for implementation tasks |
| E2 | **Task-relevant references** | When `project-best-practices` exists and its router names references per task type: for each task type in the plan, the matching `.agents/skills/project-best-practices/references/<topic>.md` is in **Context references** or handoff; skip when it names none |
| E3 | **Sibling skills** | When the project-best-practices router names sibling skills for a task type present in the plan: those skills are in **Context references** or handoff |
| E4 | **code user rule** | Open tasks edit source: **Fresh chat handoff** requires the **code** user rule checklist before marking tasks done |

### G — Approved brief (mandatory)

The brief is the `propose-plan` output at `.local/<slug>/brief.md`: its main goals and non-goals, success criteria, and decision log. Key-impact and implementation detail have the meanings given in `propose-plan` § Levels and aspects.

| ID | Check | Pass when |
| --- | --- | --- |
| G1 | **Approved brief linked** | Context references link `.local/<slug>/brief.md`; the file exists, has frontmatter `status: approved`, and has the `## Main goals and non-goals` and `## Decision log` sections |
| G2 | **Brief goal trace** | Each open task's **Goal** line names the part of the brief's main goals or one of its success criteria it serves, or cites a Decisions row that restates a brief decision-log entry; a task that traces to neither fails |
| G3 | **Brief non-goals** | No open task's Goal, In scope or Acceptance delivers or requires a brief non-goal, and no phase name does |
| G4 | **Decisions agree with brief** | No Decisions row contradicts a brief decision-log entry; every Decisions row that settles a key-impact choice has a brief decision-log row with Source `user`, so the choice was asked and recorded first; every Decisions row that settles an implementation detail has a brief decision-log row with Source `advised` and a Reason; no key-impact choice has Source `advised` |
| G5 | **Goals and non-goals verbatim** | The plan's `## Goals and non-goals` matches the brief's `## Main goals and non-goals` section word for word (main-goal sentence, standing clean-solution goal and non-goals list); any difference fails, because the brief wins |
| G6 | **Brief decisions carried** | Every decision-log row of the approved brief appears as a plan **Decisions** row whose **Brief ref** is that row's ID, with Decision, Reason and Source copied word for word; every **Decisions** row's **Brief ref** names an ID in the brief's decision log |
| G7 | **Complete coverage** | Every success criterion is served by an open or complete task, and every aspect's **Design by aspect** section is served by an open or complete task or carries a stated no-change reason in the brief; every non-goal for an unrelated issue states its reason; no TODO or "later" item in the plan stands for a related issue |

## Output format

```markdown
# Plan check: <filename>

**Path:** `<absolute plan path>`
**Project root:** `<absolute root>`
**Verdict:** READY | NOT READY | COMPLETE
**Mode:** full | delta | final full (delta and final full runs add the lines in § Audit modes)

## Summary

<1–2 sentences: counts of fails and warns>

## Checks

| Check | Status | Notes |
|-------|--------|-------|
| Frontmatter [A1] | pass / fail / warn / skip | … |
| … | | |

## Findings

| # | Check | Location | Finding | Fix |
|---|-------|----------|---------|-----|
| 1 | Implementation order [A6] (fail) | plan line 482, Add cache layer [2.3] | … | … |
| 2 | Decision Affects [A15] (warn) | plan line 94, Cache invalidation [D4] | … | … |

## Fresh chat entry

\`\`\`
{{tool:skill-prefix}}sequential-implementation <plan-path>
\`\`\`

**Next task:** <task title> [<id>] · **Task spec:** `<path>`
```

The **Findings** table holds every fail and every warn, fails first, in check order within each group. `Fix` is concrete (the exact edit), never "review" or "consider". With no findings the table is replaced by `None.`. Per-task checks (section C) are reported by task title, with optional bracketed IDs, in Notes and in Findings.

## After NOT READY

1. Return the complete report and **Findings** table to the caller; a standalone audit remains read-only and does not instruct the user to edit files.
2. When called by `sequential-implementation`, pass the fail findings to `create-plan` for repair within the original goal, scope and approved Decisions (warn findings queue for the next replan pass, § Audit modes, Triage), then re-audit automatically; no additional proceed approval is needed. Only genuinely user-dependent decisions or authorization halt for input.
3. Do not repeat an unchanged repair/audit failure without progress: stop and explain the concrete blocker. After two consecutive `NOT READY` audits of the same plan, `create-plan`'s **Iteration cap** applies. Execution starts or resumes only on `READY`.

## Rule log

When an audit finding type recurs across audits of a plan, or across plans, the supervisor records it here and turns it into a checker rule in `check_plan_mechanical.py` or a checklist item in § Checklist or § Author per-task checklist. Each entry names the finding type by title, the recurrence evidence, and the check it became. Entries are added, never edited in place; a retired rule is marked retired in its row.

| Finding type | Became | Evidence |
| --- | --- | --- |
| Decision **Affects** out of step with the open tasks citing the Decision | A15 (mechanical) | Recurring stale Affects lists across audit versions |
| Stale references to retired tasks or Decisions | A21 (mechanical) | Recurring audit findings on superseded items still cited by open text or live rows |
| Scope paths that do not exist and carry no marker for a planned file | B8 (mechanical) | Recurring false repository claims in Scope lines |
| Statements about current code or config without a citation | B9 (citation resolution mechanical; claim coverage judgement) | Recurring unverified repository claims in task text |
| Cross-task choices left undecided until a replan | C9 and G4 checks; brief readiness items in `propose-plan` Completeness checklist | Recurring design choices settled during replans rather than in the brief |

## Related skills

| Skill | When |
| --- | --- |
| **`create-plan`** | Reads this checklist before authoring; runs the per-phase mechanical check and this checklist's per-task list while authoring; runs the final full audit; fixes gaps |
| **`sequential-implementation`** | Runs this as pre-flight; requires `READY` before starting |
| **`update-harness`** | After editing this skill file |

## Do not

- Mark `READY` with any **fail** row, or from a delta run (`READY` needs the final full audit)
- Run a delta audit without the previous **Findings** table and the touched-ID list
- Stop at the first failing check or report findings across several runs
- Assume task or note files exist without reading disk
- Edit the plan, task files or notes during a check
- Substitute chat history for missing plan sections
