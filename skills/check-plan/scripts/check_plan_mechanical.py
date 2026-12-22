#!/usr/bin/env python3
import glob
import os
import re
import sys

TASK_ID = re.compile(r"^\d+\.\d+$")
TASK_ID_TOKEN = re.compile(r"(?<![\d.])\d+\.\d+(?![\d.])")
TASK_REF = re.compile(r"(?:\[|`|\btasks?\s)(\d+\.\d+)(?![\d.])")
DECISION_ID = re.compile(r"D\d+")
DECISION_TOKEN = re.compile(r"(?<![A-Za-z0-9])D\d+(?![0-9])")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ORDER_ITEM = re.compile(r"^\s*\d+\.\s+`([^`]+)`")
ORDER_LOOSE = re.compile(r"^\s*\d+\.\s")
BACKTICK_SPAN = re.compile(r"`([^`]+)`")
REPO_PATH = re.compile(r"(?:\.\.?/)*(?:[\w.\-]+/)*[\w.\-]+(?:/|\.(?:md|pyi?|ya?ml|json|toml|j2|conf|cfg|ini|sh|tsx?|jsx?|mjs|html|css|txt|lock|go|rs|nix|tf|hcl|service|timer|env|sql|xml))")
EVIDENCE = re.compile(r"(?<![\w/.])((?:[\w.\-]+/)+[\w.\-]+\.[A-Za-z][A-Za-z0-9]*):(\d+)(?:[-–](\d+))?(?!\w)")
TARGET_MARKER = re.compile(r"Target \(task (\d+\.\d+)\)")
ACCEPTANCE_ITEM = re.compile(r"^(?:[-*]|\d+\.)\s")
EMPTY_VALUES = {"", "-", "—", "none", "n/a"}
NONE_DECISION = re.compile(r"^none\b[\s:;,.\-—–]*(.*)$", re.IGNORECASE)
SCOUT_SUMMARY = re.compile(r"^(Scout|Retro|Final)\b", re.IGNORECASE)
GOAL_SECTION = "Goals and non-goals"
GOAL_SECTION_LEGACY = "Goal and non-goals"
DECISION_COLUMNS = ["ID", "Decision", "Reason", "Source", "Brief ref", "Affects"]
OPEN_STATES = ("open", "blocked")
SCOPE_PATH_LIMIT = 8
ACCEPTANCE_LIMIT = 7
WARN_CHECKS = {"A15"}

findings = []


def add(check, location, message):
    findings.append((check, location, message))


def is_warn(check):
    return check in WARN_CHECKS


def read_lines(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read().split("\n")


def sections(lines):
    result = {}
    current = None
    for number, line in enumerate(lines, 1):
        match = re.match(r"^##\s+(.*?)\s*$", line)
        if match:
            current = match.group(1)
            result.setdefault(current, [])
            continue
        if current is not None:
            result[current].append((number, line))
    return result


def find_section(secs, name):
    for title, body in secs.items():
        if title.lower().startswith(name.lower()):
            return body
    return None


def split_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def table_rows(body):
    header = None
    for number, line in body:
        if not line.lstrip().startswith("|"):
            continue
        cells = split_row(line)
        if all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells if cell):
            continue
        if header is None:
            header = [cell.lower() for cell in cells]
            continue
        yield number, header, cells


def column(header, name):
    for index, title in enumerate(header):
        if title == name:
            return index
    return None


def classify_status(status):
    lowered = status.lower()
    if "supersed" in lowered or "❌" in status or "🚫" in status:
        return "superseded"
    if "✅" in status:
        return "complete"
    if "⏸" in status:
        return "blocked"
    if "🔄" in status or "⬜" in status:
        return "open"
    return None


def superseded_text(text):
    return re.match(r"[\s*_]*superseded\b", text, re.IGNORECASE) is not None


def mentions(text, token):
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(token)}(?![0-9])", text) is not None


def repo_path_exists(root, path):
    full = os.path.join(root, path)
    return bool(glob.glob(full)) if "*" in path else os.path.exists(full)


def parse_project_root(lines, plan_path):
    for line in lines:
        match = re.search(r"\*\*Project root:\*\*\s*`([^`]+)`", line)
        if match:
            return match.group(1)
    parts = os.path.abspath(plan_path).split(os.sep)
    if ".local" in parts:
        return os.sep.join(parts[: parts.index(".local")]) or os.sep
    return os.path.dirname(os.path.abspath(plan_path))


def secondary_root_line(lines):
    for number, line in enumerate(lines, 1):
        match = re.search(r"\*\*Secondary roots:\*\*(.*)$", line)
        if match:
            return number, match.group(1)
    return None, None


def parse_secondary_roots(lines, plan_loc):
    number, value = secondary_root_line(lines)
    if value is None:
        return []
    location = f"{plan_loc}:{number}"
    spans = BACKTICK_SPAN.findall(value)
    if not spans or BACKTICK_SPAN.sub("", value).strip(" ,;\t"):
        add("PARSE", location, "Secondary roots is not a list of backticked absolute paths separated by commas")
        return []
    roots = []
    for span in spans:
        if not os.path.isabs(span):
            add("A2", location, f"Secondary root is not an absolute path: {span}")
        elif not os.path.isdir(span):
            add("A2", location, f"Secondary root directory does not exist: {span}")
        else:
            roots.append(span)
    return roots


def parse_tasks(secs, plan_loc):
    body = find_section(secs, "Phases")
    tasks = {}
    if body is None:
        add("PARSE", plan_loc, "no `## Phases` section")
        return tasks
    phase = None
    pending = []
    headings = {}
    for number, line in body:
        heading = re.match(r"^###\s+Phase\s+(\d+)\b", line)
        if heading:
            phase = heading.group(1)
            headings.setdefault(phase, number)
        pending.append((number, line, phase))
    by_phase = {}
    for number, line, phase in pending:
        by_phase.setdefault(phase, []).append((number, line))
    for phase, rows in by_phase.items():
        for number, header, cells in table_rows(rows):
            ids = column(header, "task id")
            if ids is None:
                continue
            summary = column(header, "summary")
            status = column(header, "status")
            details = column(header, "details")
            if summary is None or status is None or details is None or len(cells) != len(header):
                add("PARSE", f"{plan_loc}:{number}", "phase table row does not match its header columns")
                continue
            task_id = cells[ids].strip("` ")
            location = f"{plan_loc}:{number} task {task_id}"
            if not TASK_ID.match(task_id):
                add("A5", location, f"task ID `{task_id}` is not <phase>.<sequence>")
            elif phase is not None and task_id.split(".")[0] != phase:
                add("A5", location, f"task ID `{task_id}` sits under Phase {phase}")
            if task_id in tasks:
                add("A5", location, f"duplicate task ID `{task_id}` (first at line {tasks[task_id]['line']})")
                continue
            state = classify_status(cells[status])
            if state is None:
                add("PARSE", location, f"unrecognised status `{cells[status]}`")
                state = "open"
            tasks[task_id] = {
                "line": number,
                "summary": cells[summary],
                "state": state,
                "details": cells[details],
            }
    if not headings:
        add("A5", plan_loc, "no `### Phase N` heading under `## Phases`")
    for phase, number in headings.items():
        if not any(task_id.split(".")[0] == phase for task_id in tasks):
            add("A5", f"{plan_loc}:{number}", f"Phase {phase} has no task table rows")
    if not tasks:
        add("A5", plan_loc, "no task rows found under `## Phases`")
    return tasks


def parse_order(secs, plan_loc):
    body = find_section(secs, "Implementation order")
    if body is None:
        add("A6", plan_loc, "no `## Implementation order` section")
        return []
    order = []
    for number, line in body:
        if not ORDER_LOOSE.match(line):
            continue
        match = ORDER_ITEM.match(line)
        if not match:
            add("PARSE", f"{plan_loc}:{number}", "Implementation order item is not a numbered backticked task ID")
            continue
        order.append((number, match.group(1)))
    return order


def check_order(tasks, order, plan_loc):
    seen = {}
    for number, task_id in order:
        location = f"{plan_loc}:{number} task {task_id}"
        if task_id in seen:
            add("A6", location, f"`{task_id}` listed twice in Implementation order")
            continue
        seen[task_id] = number
        task = tasks.get(task_id)
        if task is None:
            add("A7", location, f"`{task_id}` is in Implementation order but not in Phases")
        elif task["state"] in ("complete", "superseded"):
            add("A6", location, f"`{task_id}` is {task['state']} but still in Implementation order")
    for task_id, task in tasks.items():
        if task["state"] == "open" and task_id not in seen:
            add("A6", f"{plan_loc}:{task['line']} task {task_id}", f"open task `{task_id}` is missing from Implementation order")


def parse_decisions(secs, plan_loc):
    body = find_section(secs, "Decisions")
    if body is None:
        add("A8", plan_loc, "no `## Decisions` section")
        return {}
    rows = {}
    for number, _header, cells in table_rows(body):
        first = cells[0].strip("` ")
        if not DECISION_ID.fullmatch(first):
            continue
        if first in rows:
            add("A8", f"{plan_loc}:{number}", f"duplicate Decision ID `{first}`")
            continue
        decision = cells[1] if len(cells) > 1 else ""
        affects = cells[5] if len(cells) > 5 else ""
        rows[first] = {
            "line": number,
            "decision": decision,
            "affects": affects,
            "text": "|".join(cells[1:]),
            "superseded": superseded_text(decision),
        }
    return rows


def check_goal_section(secs, plan_loc):
    body = find_section(secs, GOAL_SECTION) or find_section(secs, GOAL_SECTION_LEGACY)
    if body is None:
        add("A18", plan_loc, "no `## Goals and non-goals` section")
    elif not any(line.strip() for _, line in body):
        add("A18", plan_loc, "`## Goals and non-goals` section is empty")


def table_header(body):
    for number, line in body:
        if line.lstrip().startswith("|"):
            return number, split_row(line)
    return None, None


def check_decision_columns(secs, plan_loc):
    body = find_section(secs, "Decisions")
    if body is None:
        return
    number, header = table_header(body)
    if header is None:
        add("A19", plan_loc, "`## Decisions` section has no table")
    elif header != DECISION_COLUMNS:
        add("A19", f"{plan_loc}:{number}", f"Decisions columns are {' | '.join(header)}; expected {' | '.join(DECISION_COLUMNS)}")


def check_context_references(secs, root, plan_loc):
    body = find_section(secs, "Context references")
    if body is None:
        add("B1", plan_loc, "no `## Context references` section")
        return
    for number, header, cells in table_rows(body):
        if not header or header[0] != "file":
            continue
        location = f"{plan_loc}:{number}"
        match = re.search(r"`([^`]+)`", cells[0])
        if not match:
            add("PARSE", location, f"Context references row has no backticked path: {cells[0]}")
            continue
        path = match.group(1)
        purpose = cells[1] if len(cells) > 1 else ""
        if path.startswith(("~", "../")) or "<" in path or purpose.lower().startswith("target"):
            continue
        if not repo_path_exists(root, path):
            add("B1", location, f"linked path does not exist: {path}")


def note_paths(value):
    return [span for span in BACKTICK_SPAN.findall(value) if span.endswith(".md")]


def parse_reference(lines, label):
    for number, line in enumerate(lines, 1):
        match = re.match(rf"^\s*-\s*(?:\*\*{label}:\*\*|\*\*{label}\*\*:|{label}:)\s*(.*)$", line)
        if match:
            return number, match.group(1).strip()
    return None, None


def check_decisions_line(where, lines, decisions):
    number, value = parse_reference(lines, "Decisions")
    if value is None:
        add("C9", where, "no Decisions line; cite the Decision IDs or `none` with a reason")
        return []
    location = f"{where}:{number}"
    value = value.replace("`", "")
    if not value.strip("-—– "):
        add("C9", location, "Decisions line is empty; cite the Decision IDs or `none` with a reason")
        return []
    none_reason = NONE_DECISION.match(value)
    if none_reason:
        if not none_reason.group(1).strip():
            add("C9", location, "Decisions is `none` without a reason")
        return []
    cited = DECISION_ID.findall(value)
    leftover = DECISION_ID.sub("", value)
    if not cited or re.sub(r"[\s,;]+", "", leftover):
        add("PARSE", location, f"Decisions line is not a list of D<n> IDs or `none` with a reason: {value}")
    for decision in cited:
        if decision not in decisions:
            add("C9", location, f"cited Decision `{decision}` does not exist in the plan")
    return cited


def load_tasks(tasks, plan_dir, root, plan_loc):
    parsed = {}
    for task_id, task in tasks.items():
        if task["state"] not in OPEN_STATES:
            continue
        details = task["details"]
        location = f"{plan_loc}:{task['line']} task {task_id}"
        if details.strip("` ") in EMPTY_VALUES:
            add("C9", location, "open task has no task file, so it has no Decisions line")
            continue
        link = LINK.search(details)
        if not link:
            add("PARSE", location, f"Details cell is neither `—` nor a markdown link: {details}")
            continue
        target = os.path.normpath(os.path.join(plan_dir, link.group(1)))
        if not target.endswith(".md") or not os.path.isfile(target):
            add("B4", location, f"task file not readable: {link.group(1)}")
            continue
        if os.path.commonpath([os.path.abspath(root), os.path.abspath(target)]) != os.path.abspath(root):
            add("B4", location, f"task file is outside the project root: {link.group(1)}")
            continue
        lines = read_lines(target)
        secs = sections(lines)
        acceptance = find_section(secs, "Acceptance") or []
        parsed[task_id] = {
            "target": target,
            "lines": lines,
            "secs": secs,
            "acceptance": "\n".join(line for _, line in acceptance),
        }
    return parsed


def check_scope(where, record, tasks, roots):
    body = find_section(record["secs"], "Scope")
    if body is None:
        add("C3", where, "no `## Scope` section")
        return
    paths = set()
    for number, line in body:
        spans = list(dict.fromkeys(span for span in BACKTICK_SPAN.findall(line) if REPO_PATH.fullmatch(span)))
        paths.update(spans)
        location = f"{where}:{number}"
        marker = TARGET_MARKER.search(line)
        if marker:
            if marker.group(1) not in tasks:
                add("B8", location, f"Target marker names task {marker.group(1)}, which is not in Phases")
            continue
        for span in spans:
            if "/" not in span or span.startswith("../") or any(repo_path_exists(base, span) for base in roots):
                continue
            add("B8", location, f"Scope path does not exist under the project root or a secondary root: {span}; if this task creates it, mark the line `Target (task <id>)`")
    if len(paths) > SCOPE_PATH_LIMIT:
        add("C3", where, f"Scope names {len(paths)} paths; limit is {SCOPE_PATH_LIMIT}")


def check_acceptance(where, record):
    items = [line for line in record["acceptance"].split("\n") if ACCEPTANCE_ITEM.match(line)]
    verification = find_section(record["secs"], "Verification") or []
    if not items and not any(line.strip() for _, line in verification):
        add("C4", where, "no Acceptance items and no Verification content")
    if len(items) > ACCEPTANCE_LIMIT:
        add("C5", where, f"{len(items)} Acceptance items; limit is {ACCEPTANCE_LIMIT}")


def check_decision_coverage(where, record, cited):
    testable = [line for line in record["lines"] if "not testable at task level" in line.lower()]
    for decision in cited:
        if not any(mentions(text, decision) for text in [record["acceptance"], *testable]):
            add("C19", where, f"Decision {decision} is neither cited by an Acceptance item nor marked `Not testable at task level`")


def check_dependencies(where, task_id, record, tasks, position):
    number, value = parse_reference(record["lines"], "Depends on")
    if value is None or value.lower() in EMPTY_VALUES:
        return
    location = f"{where}:{number}"
    deps = TASK_ID_TOKEN.findall(value)
    if not deps:
        add("PARSE", location, f"Depends on is not a list of task IDs or `none`: {value}")
    for dep in deps:
        if dep not in tasks:
            add("C8", location, f"depends on {dep}, which is not in Phases")
        elif dep in position and task_id in position and position[dep] > position[task_id]:
            add("C8", location, f"depends on {dep}, which comes later in Implementation order")


def check_evidence(where, record, root):
    for number, line in enumerate(record["lines"], 1):
        for match in EVIDENCE.finditer(line):
            path, start, end = match.group(1), int(match.group(2)), match.group(3)
            if path.startswith("../"):
                continue
            location = f"{where}:{number}"
            candidates = [os.path.join(root, path), os.path.join(os.path.dirname(record["target"]), path)]
            found = next((candidate for candidate in candidates if os.path.isfile(candidate)), None)
            if found is None:
                add("B9", location, f"evidence citation {path}:{start} does not resolve to a file")
                continue
            lines_in_file = read_lines(found)
            total = len(lines_in_file) - 1 if lines_in_file[-1] == "" else len(lines_in_file)
            if int(end or start) > total:
                add("B9", location, f"evidence citation {path}:{match.group(2)} points past the end of the file ({total} lines)")


def check_tasks(tasks, order, decisions, parsed, notes_dir, root, secondary, plan_loc):
    roots = [root, *secondary]
    position = {task_id: index for index, (_, task_id) in enumerate(order)}
    produced = {}
    for task_id, record in parsed.items():
        number, value = parse_reference(record["lines"], "Notes out")
        if value is None or value.lower() in EMPTY_VALUES:
            continue
        for path in note_paths(value):
            full = os.path.normpath(os.path.join(os.path.dirname(record["target"]), path))
            produced.setdefault(full, []).append(task_id)
            if os.path.commonpath([notes_dir, full]) != notes_dir:
                add("C11", f"task {task_id} {record['target']}:{number}", f"Notes out outside the plan notes/ folder: {path}")
        if not note_paths(value):
            add("PARSE", f"task {task_id} {record['target']}:{number}", f"Notes out has no backticked .md path: {value}")

    for task_id, record in parsed.items():
        task = tasks[task_id]
        lines = record["lines"]
        where = f"task {task_id} {record['target']}"
        cited = check_decisions_line(where, lines, decisions)
        check_decision_coverage(where, record, cited)
        check_scope(where, record, tasks, roots)
        check_acceptance(where, record)
        check_dependencies(where, task_id, record, tasks, position)
        check_evidence(where, record, root)
        number, value = parse_reference(lines, "Notes in")
        if value is not None and value.lower() not in EMPTY_VALUES:
            paths = note_paths(value)
            if not paths:
                add("PARSE", f"{where}:{number}", f"Notes in has no backticked .md path: {value}")
            for path in paths:
                full = os.path.normpath(os.path.join(os.path.dirname(record["target"]), path))
                if os.path.exists(full):
                    continue
                producers = produced.get(full, [])
                if not producers:
                    add("C10", f"{where}:{number}", f"note does not exist and no task lists it in Notes out: {path}")
                    continue
                if task_id not in position:
                    continue
                if not any(position.get(p, len(position)) < position[task_id] for p in producers):
                    add("C10", f"{where}:{number}", f"note {path} is produced only by later tasks ({', '.join(producers)})")
        report_only = SCOUT_SUMMARY.match(task["summary"]) or any("report-only" in line.lower() for line in lines)
        _, value_out = parse_reference(lines, "Notes out")
        if report_only and (value_out is None or value_out.lower() in EMPTY_VALUES):
            add("C11", where, "scout, retro or report-only task has no Notes out")


def task_key(task_id):
    return tuple(int(part) for part in task_id.split("."))


def check_affects(decision_rows, parsed, plan_loc):
    cited = {}
    for task_id, record in parsed.items():
        _, value = parse_reference(record["lines"], "Decisions")
        for decision in DECISION_ID.findall(value or ""):
            cited.setdefault(decision, set()).add(task_id)
    for decision_id, row in decision_rows.items():
        if row["superseded"] or re.search(r"\ball\b", row["affects"], re.IGNORECASE):
            continue
        listed = set(TASK_ID_TOKEN.findall(row["affects"]))
        expected = cited.get(decision_id, set())
        if listed == expected:
            continue
        missing = sorted(expected - listed, key=task_key)
        extra = sorted(listed - expected, key=task_key)
        add(
            "A15",
            f"{plan_loc}:{row['line']} decision {decision_id}",
            f"Affects differs from the open tasks citing it: missing {', '.join(missing) or 'none'}; extra {', '.join(extra) or 'none'}",
        )


def check_retired_references(tasks, decision_rows, parsed, plan_loc):
    retired_tasks = {task_id for task_id, task in tasks.items() if task["state"] == "superseded"}
    retired_decisions = {decision_id for decision_id, row in decision_rows.items() if row["superseded"]}
    if not retired_tasks and not retired_decisions:
        return

    def scan(location, text):
        for ref in TASK_REF.findall(text):
            if ref in retired_tasks:
                add("A21", location, f"refers to superseded or retired task {ref}")
        for ref in DECISION_TOKEN.findall(text):
            if ref in retired_decisions:
                add("A21", location, f"refers to superseded Decision {ref}")

    for task_id, task in tasks.items():
        if task["state"] not in OPEN_STATES:
            continue
        scan(f"{plan_loc}:{task['line']} task {task_id}", task["summary"])
        record = parsed.get(task_id)
        if record:
            for number, line in enumerate(record["lines"], 1):
                scan(f"task {task_id} {record['target']}:{number}", line)
    for decision_id, row in decision_rows.items():
        if row["superseded"]:
            continue
        location = f"{plan_loc}:{row['line']} decision {decision_id}"
        scan(location, row["text"])
        for ref in TASK_ID_TOKEN.findall(row["affects"]):
            if ref in retired_tasks:
                add("A21", location, f"Affects names superseded or retired task {ref}")


def main(argv):
    if len(argv) != 2:
        print("usage: check_plan_mechanical.py <plan-path>", file=sys.stderr)
        return 2
    plan_path = os.path.abspath(argv[1])
    if not os.path.isfile(plan_path):
        print(f"PARSE | {plan_path} | plan file not found")
        return 1
    lines = read_lines(plan_path)
    plan_loc = plan_path
    secs = sections(lines)
    root = parse_project_root(lines, plan_path)
    plan_dir = os.path.dirname(plan_path)
    slug = re.sub(r"-plan\.md$", "", os.path.basename(plan_path))
    notes_dir = os.path.join(plan_dir, slug, "notes")

    tasks = parse_tasks(secs, plan_loc)
    order = parse_order(secs, plan_loc)
    decision_rows = parse_decisions(secs, plan_loc)
    check_goal_section(secs, plan_loc)
    check_decision_columns(secs, plan_loc)
    check_order(tasks, order, plan_loc)
    check_context_references(secs, root, plan_loc)
    secondary = parse_secondary_roots(lines, plan_loc)
    parsed = load_tasks(tasks, plan_dir, root, plan_loc)
    check_tasks(tasks, order, decision_rows, parsed, notes_dir, root, secondary, plan_loc)
    check_affects(decision_rows, parsed, plan_loc)
    check_retired_references(tasks, decision_rows, parsed, plan_loc)

    fails = sum(1 for check, _, _ in findings if not is_warn(check))
    for check, location, message in findings:
        print(f"{check} | {location} | {message}")
    print(f"{len(findings)} finding(s), {fails} fail; {len(tasks)} tasks, {len(order)} in order, {len(decision_rows)} decisions", file=sys.stderr)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
