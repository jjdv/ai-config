import os
import shutil
import subprocess
import sys
import tempfile
import unittest

CHECKER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "check_plan_mechanical.py")
TMP_BASE = os.environ.get("CHECK_PLAN_TEST_TMP") or None
OPEN = "⬜ Open"
SUPERSEDED = "🚫 Superseded"


class Project:
    def __init__(self, test):
        if TMP_BASE:
            os.makedirs(TMP_BASE, exist_ok=True)
        self.root = tempfile.mkdtemp(prefix="check-plan-", dir=TMP_BASE)
        test.addCleanup(shutil.rmtree, self.root, True)
        self.plan_rel = ".local/fixture-plan.md"
        self.plan = os.path.join(self.root, self.plan_rel)
        self.decisions = {}
        self.tasks = {}
        self.order = None
        self.secondary_value = None
        self.goal_heading = "## Goals and non-goals"
        self.other_roots = []
        for _ in range(2):
            other = tempfile.mkdtemp(prefix="check-plan-secondary-", dir=TMP_BASE)
            test.addCleanup(shutil.rmtree, other, True)
            self.other_roots.append(other)
        self.write("lib/ictl.py", "x\n", base=self.other_roots[0])
        self.write("api/client.py", "x\n", base=self.other_roots[1])
        self.write("src/app.py", "one\ntwo\nthree\n")
        self.write("docs/guide.md", "guide\n")

    def write(self, rel, text, base=None):
        path = os.path.join(base or self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def secondary(self, *paths):
        self.secondary_value = ", ".join(f"`{path}`" for path in paths)
        return self

    def secondary_lines(self):
        if self.secondary_value is None:
            return []
        return [f"**Secondary roots:** {self.secondary_value}"]

    def decide(self, decision_id, text, affects):
        self.decisions[decision_id] = (text, affects)

    def task(
        self,
        task_id,
        summary="Work item",
        decisions="D1",
        scope=("`src/app.py`",),
        acceptance=("[D1] holds: the app module exists.",),
        verification="Run the fixture.",
        depends=None,
        refs=(),
        context="None.",
        status=OPEN,
    ):
        self.tasks[task_id] = dict(
            summary=summary,
            decisions=decisions,
            scope=list(scope),
            acceptance=list(acceptance),
            verification=verification,
            depends=depends,
            refs=list(refs),
            context=context,
            status=status,
        )

    def baseline(self):
        self.decide("D1", "The app module provides the entry point.", "1.1")
        self.decide("D2", "The guide names the app.", "1.1, 1.2")
        self.task(
            "1.1",
            decisions="D1, D2",
            acceptance=["[D1] holds: the app module exists.", "[D2] holds: the guide is unchanged."],
            context="Current code: `src/app.py:1-3`.",
        )
        self.task(
            "1.2",
            decisions="D2",
            scope=["`docs/guide.md`"],
            acceptance=["[D2] holds: the guide names the app."],
            depends="1.1",
        )
        return self

    def render(self):
        order = self.order if self.order is not None else [t for t, r in self.tasks.items() if r["status"] == OPEN]
        lines = [
            "# Fixture plan",
            "",
            f"**Project root:** `{self.root}`",
            *self.secondary_lines(),
            "",
            self.goal_heading,
            "",
            "Exercise the mechanical checks.",
            "",
            "## Context references",
            "",
            "| File | Purpose |",
            "| --- | --- |",
            "| `src/app.py` | app module |",
            "",
            "## Decisions",
            "",
            "| ID | Decision | Reason | Source | Brief ref | Affects |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for decision_id, (text, affects) in self.decisions.items():
            lines.append(f"| {decision_id} | {text} | reason | user | none | {affects} |")
        lines += ["", "## Implementation order", ""]
        lines += [f"{index}. `{task_id}`" for index, task_id in enumerate(order, 1)]
        lines += ["", "## Phases", ""]
        phases = {}
        for task_id in sorted(self.tasks, key=lambda t: tuple(int(p) for p in t.split("."))):
            phases.setdefault(task_id.split(".")[0], []).append(task_id)
        for phase, ids in phases.items():
            lines += [
                f"### Phase {phase}",
                "",
                "| Task ID | Summary | Agent | Status | Details |",
                "| --- | --- | --- | --- | --- |",
            ]
            for task_id in ids:
                record = self.tasks[task_id]
                details = f"[task](fixture/tasks/{task_id}.md)" if record["status"] == OPEN else "—"
                lines.append(f"| `{task_id}` | {record['summary']} | standard | {record['status']} | {details} |")
            lines.append("")
        return "\n".join(lines) + "\n"

    def task_file(self, record):
        refs = [f"- Decisions: {record['decisions']}", "- Notes in: none", "- Notes out: none"]
        if record["depends"]:
            refs.append(f"- Depends on: {record['depends']}")
        refs += record["refs"]
        lines = [
            "**Status:** open",
            "",
            "## Goal",
            "",
            "Fixture goal.",
            "",
            "## Scope",
            "",
            *[f"- {item}" for item in record["scope"]],
            "",
            "## References",
            "",
            *refs,
            "",
            "## Docs impact",
            "",
            "None.",
            "",
            "## Acceptance",
            "",
            *[f"- [ ] {item}" for item in record["acceptance"]],
            "",
            "## Verification",
            "",
            record["verification"],
            "",
            "## Context",
            "",
            record["context"],
            "",
        ]
        return "\n".join(lines)

    def run(self):
        self.write(self.plan_rel, self.render())
        for task_id, record in self.tasks.items():
            if record["status"] == OPEN:
                self.write(f".local/fixture/tasks/{task_id}.md", self.task_file(record))
        result = subprocess.run(
            [sys.executable, "-I", CHECKER, self.plan], capture_output=True, text=True
        )
        findings = [tuple(line.split(" | ", 2)) for line in result.stdout.splitlines() if line.strip()]
        return result.returncode, findings


def has(findings, check, needle):
    return any(f[0] == check and needle in f[2] for f in findings)


class CheckPlanMechanicalTests(unittest.TestCase):
    def test_valid_plan_has_no_findings(self):
        code, findings = Project(self).baseline().run()
        self.assertEqual(findings, [])
        self.assertEqual(code, 0)

    def test_a18_legacy_goal_heading_still_passes(self):
        project = Project(self).baseline()
        project.goal_heading = "## Goal and non-goals"
        _, findings = project.run()
        self.assertFalse(any(f[0] == "A18" for f in findings), findings)

    def test_c19_decision_without_acceptance_coverage(self):
        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/guide.md`"], acceptance=["The guide is updated."], depends="1.1")
        code, findings = project.run()
        self.assertTrue(has(findings, "C19", "Decision D2"))
        self.assertEqual(code, 1)

    def test_c19_not_testable_line_satisfies_coverage(self):
        project = Project(self).baseline()
        project.task(
            "1.2",
            decisions="D2",
            scope=["`docs/guide.md`"],
            acceptance=["The guide is updated."],
            depends="1.1",
            refs=["- Not testable at task level: [D2] wording is judged by review."],
        )
        _, findings = project.run()
        self.assertFalse(any(f[0] == "C19" for f in findings), findings)

    def test_c9_decisions_line_format(self):
        project = Project(self).baseline()
        project.task("1.2", decisions="D9", scope=["`docs/guide.md`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "C9", "D9"))

        project = Project(self).baseline()
        project.task("1.2", decisions="none", scope=["`docs/guide.md`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "C9", "without a reason"))

        project = Project(self).baseline()
        project.task("1.2", decisions="D2 and some prose", scope=["`docs/guide.md`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "PARSE", "not a list of D<n> IDs"))

    def test_a15_affects_matches_citing_open_tasks(self):
        project = Project(self).baseline()
        project.decide("D2", "The guide names the app.", "1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "A15", "missing 1.2"))

        project = Project(self).baseline()
        project.decide("D1", "The app module provides the entry point.", "1.1, 1.2")
        _, findings = project.run()
        self.assertTrue(has(findings, "A15", "extra 1.2"))

    def test_a21_superseded_task_and_decision_references(self):
        project = Project(self).baseline()
        project.decide("D3", "**Superseded: replaced by D2.** Old text.", "none")
        project.task("2.9", summary="Old work", decisions="none; retired", acceptance=[], status=SUPERSEDED)
        project.order = ["1.1", "1.2"]
        project.task(
            "1.2",
            decisions="D2, D3",
            scope=["`docs/guide.md`"],
            acceptance=["[D2] holds: the guide names the app.", "[D3] holds: the old wording is gone."],
            depends="1.1",
            refs=["- Notes: see task 2.9 for the retired wording."],
        )
        _, findings = project.run()
        self.assertTrue(has(findings, "A21", "task 2.9"))
        self.assertTrue(has(findings, "A21", "superseded Decision D3"))

    def test_c8_dependency_order_and_existence(self):
        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=["[D1] holds: x.", "[D2] holds: y."], depends="1.2")
        _, findings = project.run()
        self.assertTrue(has(findings, "C8", "comes later in Implementation order"))

        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/guide.md`"], acceptance=["[D2] holds: x."], depends="9.9")
        _, findings = project.run()
        self.assertTrue(has(findings, "C8", "9.9, which is not in Phases"))

        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/guide.md`"], acceptance=["[D2] holds: x."], depends="soon")
        _, findings = project.run()
        self.assertTrue(has(findings, "PARSE", "Depends on is not a list"))

    def test_b8_scope_path_existence_and_marker(self):
        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/new.md`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "B8", "docs/new.md"))

        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/new.md` (Target (task 1.2))"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertFalse(any(f[0] == "B8" for f in findings), findings)

        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/new.md` (Target (task 7.7))"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "B8", "Target marker names task 7.7"))

    def test_b8_ignores_bare_names_and_dotted_identifiers(self):
        project = Project(self).baseline()
        project.task(
            "1.2",
            decisions="D2",
            scope=["`docs/guide.md`", "`args.role` and `dispatch.py` and `secret.get`"],
            acceptance=["[D2] holds: x."],
            depends="1.1",
        )
        _, findings = project.run()
        self.assertFalse(any(f[0] == "B8" for f in findings), findings)
        self.assertFalse(any(f[0] == "C3" for f in findings), findings)

    def test_c3_scope_path_limit(self):
        for count, expect in ((8, False), (9, True)):
            project = Project(self).baseline()
            for index in range(count):
                project.write(f"src/mod{index}.py", "x\n")
            project.task("1.2", decisions="D2", scope=[f"`src/mod{i}.py`" for i in range(count)], acceptance=["[D2] holds: x."], depends="1.1")
            _, findings = project.run()
            self.assertEqual(has(findings, "C3", f"Scope names {count} paths"), expect, findings)

    def test_c4_and_c5_acceptance(self):
        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`docs/guide.md`"], acceptance=[], verification="", depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "C4", "no Acceptance items"))

        items = [f"[D1] holds: item {i}." for i in range(8)]
        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=items + ["[D2] holds: y."])
        _, findings = project.run()
        self.assertTrue(has(findings, "C5", "9 Acceptance items; limit is 7"))

        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=[f"[D1] holds: item {i}." for i in range(6)] + ["[D2] holds: y."])
        _, findings = project.run()
        self.assertFalse(any(f[0] in ("C4", "C5") for f in findings), findings)

    def test_b9_evidence_citations(self):
        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=["[D1] holds: x.", "[D2] holds: y."], context="See `src/app.py:4`.")
        _, findings = project.run()
        self.assertTrue(has(findings, "B9", "points past the end of the file (3 lines)"))

        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=["[D1] holds: x.", "[D2] holds: y."], context="See `src/missing.py:1`.")
        _, findings = project.run()
        self.assertTrue(has(findings, "B9", "does not resolve to a file"))

        project = Project(self).baseline()
        project.task("1.1", decisions="D1, D2", acceptance=["[D1] holds: x.", "[D2] holds: y."], context="See `src/app.py:1-3`.")
        _, findings = project.run()
        self.assertFalse(any(f[0] == "B9" for f in findings), findings)

    def test_warn_only_plan_exits_zero(self):
        project = Project(self).baseline()
        project.decide("D2", "The guide names the app.", "1.1")
        code, findings = project.run()
        self.assertTrue(has(findings, "A15", "missing 1.2"), findings)
        self.assertEqual(code, 0, findings)

    def test_b8_scope_paths_resolve_against_secondary_roots(self):
        project = Project(self).baseline()
        project.secondary(*project.other_roots)
        project.task("1.2", decisions="D2", scope=["`lib/ictl.py`", "`api/client.py`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertFalse(any(f[0] in ("B8", "A2", "PARSE") for f in findings), findings)

        project = Project(self).baseline()
        project.task("1.2", decisions="D2", scope=["`lib/ictl.py`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "B8", "lib/ictl.py"), findings)

        project = Project(self).baseline()
        project.secondary(project.other_roots[1])
        project.task("1.2", decisions="D2", scope=["`lib/ictl.py`"], acceptance=["[D2] holds: x."], depends="1.1")
        _, findings = project.run()
        self.assertTrue(has(findings, "B8", "or a secondary root: lib/ictl.py"), findings)

        project = Project(self).baseline()
        project.secondary(*project.other_roots)
        project.task("1.2", decisions="D2", scope=["`lib/missing.py`", "`common/`"], acceptance=["[D2] holds: x."], depends="1.1")
        code, findings = project.run()
        self.assertTrue(has(findings, "B8", "lib/missing.py"), findings)
        self.assertTrue(has(findings, "B8", "common/"), findings)
        self.assertEqual(code, 1, findings)

    def test_secondary_root_line_is_absolute_existing_directories(self):
        project = Project(self).baseline()
        project.secondary(os.path.join(project.root, "no-such-repo"))
        code, findings = project.run()
        self.assertTrue(has(findings, "A2", "does not exist"), findings)
        self.assertEqual(code, 1, findings)

        project = Project(self).baseline()
        project.secondary("relative/repo")
        _, findings = project.run()
        self.assertTrue(has(findings, "A2", "not an absolute path"), findings)

        project = Project(self).baseline()
        project.secondary_value = project.other_roots[0]
        _, findings = project.run()
        self.assertTrue(has(findings, "PARSE", "Secondary roots is not a list"), findings)


if __name__ == "__main__":
    unittest.main()
