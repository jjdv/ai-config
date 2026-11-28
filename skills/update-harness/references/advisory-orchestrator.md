# Advisory tier orchestration

Unified `staff` and `principal` agents are **orchestrators**: their pinned `model:staff` / `model:principal` runtime gathers context within the spawn **Authorization**, then performs **exactly one tier-judgement step** per advisory slice. That step runs inside the agent's `## Supervisor runtime` section (tool-local body, not in the canonical agent). Invoking tier judgement inside the orchestrator does **not** count toward the three-level spawn cap in the base rule (**Advisory judgement depth exception**).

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

The orchestrator agent's canonical `model` and `effort` frontmatter pin the **gather** runtime only, not tier judgement.

## Internal backend template

After gathering facts within **Authorization**, invoke **exactly one** judgement subagent per slice through the tool's **spawn-agent** capability (see `placeholders.json` `tool:spawn-agent`).

- Pass **judgement** model and effort from `judgement:model:*` and optional `judgement:effort:*` at invoke time.
- The judgement subagent selector **must not** be the tier orchestrator name (`staff` or `principal`).
- The judgement subagent **must not** spawn further advisory tiers.
- The judgement prompt is **read-only** toward product code and config unless **Authorization** names artifact paths; embed gathered facts and the advisory brief.
- **Forbidden:** passing the orchestrator's model or effort on the judgement spawn.

Do not perform staff- or principal-tier analysis in the orchestrator except by delegating through this single judgement invocation.

## External backend template

When `spawn:tier-backend` is `external`, or the spawn prompt overrides to external, invoke tier judgement through the CLI or external API documented in the tool's `profile.md` (model and effort per that profile). One invocation per slice; same read-only judgement prompt contract as the internal backend.

## Forbidden patterns

- Nested `staff` or `principal` spawns to deliver judgement (orchestrator spawning itself or the sibling tier for judgement).
- Passing the orchestrator model on the judgement spawn.
- Reaching a tier conclusion in the orchestrator without completing tier judgement for that slice.

## Bootstrap

During discovery (see `BOOTSTRAP.md`): find judgement-capable models, set `judgement:model:*` and optional `judgement:effort:*`, set `spawn:tier-backend`, and **author** `supervisor-runtime:staff` and `supervisor-runtime:principal` by adapting this document's internal and external templates to the tool's spawn and CLI facts. Show the bodies in the setup preview tables. At install time, `profile.md` § Rendering rules inserts each body under `## Supervisor runtime` on the matching agent.