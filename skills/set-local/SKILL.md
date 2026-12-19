---
name: set-local
description: "Changes the current tool's machine-local execution routing or item exclusions. Direct invocation only: `{{tool:skill-prefix}}set-local execution`, `{{tool:skill-prefix}}set-local skill|agent|rule <name>`, or `{{tool:skill-prefix}}set-local un-exclude skill|agent|rule <name>`."
invocation: explicit
---

# set-local

## Execution routing

Run `{{tool:skill-prefix}}set-local execution` to reconfigure execution tiers for the current tool. Use the current tool directory resolution below and read its `profile.md`, `placeholders.json` and `registry.json`. Read the shared procedure in `update-harness/references/execution-routing.md`.

1. Show the effective backend and native model and effort for junior, standard and senior, including effective installed values and the mapped values when they differ, along with any saved external model, effort and binding. A tier with no backend entry resolves to native.
2. Ask the user for each tier's backend and model and effort choices, offering to retain existing values explicitly. Where a managed native definition has an override, ask whether to retain it or replace it with the chosen mapped value. For each selected external route, verify the external settings and direct headless CLI binding against the shared procedure. Resolve invalid or unavailable selections with the user before writing.
3. Preview the complete proposed local map changes, including every changed binding and any confirmed native override replacements, and obtain confirmation. Preserve inactive settings for later switching. Write the confirmed execution choices to `placeholders.json` and record the decisions in `profile.md` under Confirmed decisions. Preserve unrelated entries in both files.
4. Run `update-harness` for every affected managed item, including each named native override replacement even when its map hash stays the same, using the map-hash inputs to determine remaining scope and following its ownership and verification rules. Report any pending sync. Ordinary reconciliation uses the stored choices.

## Item exclusions

Mark an item **machine-local** for the **current tool**: skipped by `merge-ai-config` and `update-harness` in this tool on this machine. File: `${XDG_CONFIG_HOME:-$HOME/.config}/ai/<tool-id>/profile.md`, section `## Excluded items` (never in the repo). Exclusions are per tool: run `set-local` in each tool that should skip the item.

## Input

| Kind | Aliases | Kind stored | Name stored |
| --- | --- | --- | --- |
| Skill | `skill`, `skills` | `skill` | folder name |
| Agent | `agent`, `agents`, `subagent` | `agent` | filename stem (no `.md`) |
| Rule | `rule`, `rules` | `rule` | rule stem (no `.md`) |

e.g. `{{tool:skill-prefix}}set-local skill create-pr-tiny`; `{{tool:skill-prefix}}set-local un-exclude skill create-pr-tiny` reverses it. Missing or ambiguous kind/name → ask once.

## Procedure

1. Locate the directory under `${XDG_CONFIG_HOME:-$HOME/.config}/ai/` whose `profile.md` describes this tool (as `update-harness` does). If its `profile.md` is missing, tell the user to bootstrap this tool by following `BOOTSTRAP.md` in the ai-config clone; stop.
2. Normalize the name: trim, drop a leading `- `, `.md`, use the last path segment if given a path.
3. Add (default): under `## Excluded items`, one `kind:name` per line (e.g. `skill:create-pr-tiny`). If the line is already listed, report "already excluded" and stop; otherwise append it. Edit only this section.
4. Un-exclude (first word `un-exclude`): remove the matching `kind:name` line from `## Excluded items`. If it is not listed, report "not excluded" and stop; if only a `<kind>:*` line covers it, say so and stop. Edit only this section.
5. Confirm in one line. Do not run merge, edit the repo, or touch installed copies: an excluded item already installed stays as is, and `update-harness` lists it as "excluded". After un-exclude, the next `merge-ai-config` or `update-harness` run syncs the item.
