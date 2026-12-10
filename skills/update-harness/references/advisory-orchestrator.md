# Advisory tier orchestration

Unified `staff` and `principal` agents are **helpers** (orchestrators): they run on the `standard` agent's model and effort (canonical frontmatter `{{model:standard}}` / `{{effort:standard}}`), gather context within the spawn **Authorization**, then perform **exactly one tier-judgement step** per advisory slice. That step runs inside the agent's `## Supervisor runtime` section (tool-local body, not in the canonical agent). Invoking tier judgement inside the orchestrator does **not** count toward the three-level spawn cap in the base rule (**Advisory judgement depth exception**).

Parents pass an **advisory brief** and **Authorization**; they do **not** pre-gather product evidence whose primary deliverable is input to an imminent `staff` or `principal` spawn — the orchestrator owns gathering before judgement.

## Per-machine map entries

Record these in `placeholders.json` (names are stable across tools; values are tool-local):

| Entry | Purpose |
| --- | --- |
| `spawn:tier-backend` | `internal` or `external` — which judgement backend the orchestrator uses unless the spawn prompt states a chat override |
| `judgement:model:staff` | Model id for staff-tier judgement (internal backend) |
| `judgement:model:principal` | Model id for principal-tier judgement (internal backend) |
| `judgement:effort:staff` | Optional effort for staff-tier judgement |
| `judgement:effort:principal` | Optional effort for principal-tier judgement |
| `supervisor-runtime:staff` | Markdown body only (no heading): inserted under `## Supervisor runtime` in the rendered `staff` agent per `profile.md` § Rendering rules |
| `supervisor-runtime:principal` | Same for `principal` |

The helper's `model` and `effort` frontmatter mirror `standard` and pin the **gather** runtime only; tier judgement runs on the model and effort the tool's harness configuration sets in `judgement:model:<tier>` / `judgement:effort:<tier>`. The map therefore needs no `model:staff`, `model:principal`, `effort:staff` or `effort:principal` entries.

A body states the judgement model and effort only as `{{judgement:model:<tier>}}` and `{{judgement:effort:<tier>}}` tokens, never as literal values; render resolves them from the `judgement:*` entries (`formats.md` § 2).

## Internal backend template

After gathering facts within **Authorization**, invoke **exactly one** judgement subagent per slice through the tool's **spawn-agent** capability (see `placeholders.json` `tool:spawn-agent`).

- Pass **judgement** model and effort from `judgement:model:*` and optional `judgement:effort:*` at invoke time.
- The judgement subagent selector **must not** be the tier orchestrator name (`staff` or `principal`).
- The judgement subagent **must not** spawn further advisory tiers.
- The judgement prompt is **read-only** toward product code and config unless **Authorization** names artifact paths; embed gathered facts and the advisory brief.
- **Forbidden:** passing the helper's model or effort on the judgement spawn.

Do not perform staff- or principal-tier analysis in the orchestrator except by delegating through this single judgement invocation.

**Internal judgement failure (mandatory).** When the effective backend is **internal** and judgement cannot complete (spawn capability unavailable, invalid judgement model, invocation error), **stop**: no formal staff- or principal-tier verdict; return `needs upgrade` to the parent with the error. **Forbidden:** falling back to external CLI or API when `spawn:tier-backend` is `internal` and the spawn prompt does not state an external chat override. **Forbidden:** issuing a tier verdict from the helper model alone.

## External backend template

When `spawn:tier-backend` is `external`, or the spawn prompt overrides to external, invoke tier judgement through the CLI or external API documented in the tool's `profile.md` (model and effort per that profile). One invocation per slice; same read-only judgement prompt contract as the internal backend. This path is **not** a recovery option when internal judgement fails while the effective backend remains internal.

## Forbidden patterns

- Nested `staff` or `principal` spawns to deliver judgement (orchestrator spawning itself or the sibling tier for judgement).
- Passing the helper's model or effort on the judgement spawn.
- Reaching a tier conclusion in the orchestrator without completing tier judgement for that slice.
- Parent spawn prompts that forbid orchestrator spawns, skip **Supervisor runtime**, or demand "level N advisory only" in the sense of bypassing tier judgement.
- Preassembled **Evidence** or dossier sections in parent prompts whose purpose is to replace orchestrator gather (see base rule **Advisory orchestrator brief**).
- Silent external fallback after failed internal judgement while `spawn:tier-backend` is `internal` without chat override.

## Bootstrap

During discovery (see `BOOTSTRAP.md`): find judgement-capable models, set `judgement:model:*` and optional `judgement:effort:*`, set `spawn:tier-backend`, and **author** `supervisor-runtime:staff` and `supervisor-runtime:principal` by adapting this document's internal and external templates to the tool's spawn and CLI facts. Show the bodies in the setup preview tables. At install time, `profile.md` § Rendering rules inserts each body under `## Supervisor runtime` on the matching agent.