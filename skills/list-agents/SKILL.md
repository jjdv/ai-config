---
name: list-agents
description: "Manual-only list of the model and effort configured for every execution, advisory helper, and judgement agent for the current tool. Invoke only when the user explicitly names it."
invocation: explicit
---

# list-agents

## Manual-only gate

Run only when the user explicitly invokes this skill by name. Never auto-invoke it for related tasks, and never infer it from a question about models or agents.

## Read-only lookup

This skill never writes, edits, spawns agents, or runs judgement invocations to answer. It only reads configuration and reports it.

## Locate the current tool's configuration

Identify the current tool and read its machine-local configuration under the shared per-machine config path `~/.config/ai`: the per-tool profile and the per-tool placeholder values in that tool's folder there. Read the canonical agent definitions from the repo whose path is recorded under `~/.config/ai`.

If the current tool or its configuration cannot be identified or read, say so and stop. Never guess a value.

## Execution and advisory helper agents

Enumerate every canonical agent definition present. For each one, read its frontmatter model and effort entries:

- If the definition pins model or effort through a placeholder, resolve that placeholder through the current tool's placeholder values.
- If the definition pins no model or effort, or the placeholder has no value for this tool, or the resolved effort value is empty, report that entry as not pinned. A not pinned agent inherits the session or default setting; never fill it in by guessing.
- Classify an agent as an advisory helper when its definition presents it as a helper that gathers facts and then runs judgement for its tier. Classify every other agent as an execution agent.

Values come only from the machine-local configuration. Canonical definitions hold placeholders only, so never report canonical placeholder text as a configured value.

## Judgement agents

For each advisory tier found above, resolve the judgement model and effort placeholder values for that tier from the same machine-local configuration, and report the configured judgement backend when the configuration records one: either an in-tool spawn or an external headless judgement invocation. If no backend is recorded, report the backend as not recorded.

## Report

Report one table grouped as Execution, Advisory helpers, and Judgement, with columns Agent, Model, Effort, and Backend. Show the Backend value on judgement rows only.

| Group | Agent | Model | Effort | Backend |
| --- | --- | --- | --- | --- |
| Execution | agent name | configured value or not pinned | configured value or not pinned | |
| Advisory helpers | agent name | configured value or not pinned | configured value or not pinned | |
| Judgement | advisory tier judgement | configured value | configured value or not set | in-tool spawn, external headless judgement invocation, or not recorded |

After the table, add one short sentence naming every agent with no pinned model or effort, or stating that every listed agent has one pinned.
