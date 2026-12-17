import json
import unittest

from decision import HERE, grade


class DecisionTest(unittest.TestCase):
    def test_cases(self):
        cases = json.loads((HERE / "decisions.json").read_text())
        self.assertEqual(len(cases), len({c["id"] for c in cases}))
        self.assertEqual({c["expected"] for c in cases},
                         {"proceed", "clarify", "design", "approval", "research"})
        for case in cases:
            self.assertTrue(case["id"].isalnum())
            self.assertTrue(case["request"] and case["rationale"])

    def test_exact_source_and_no_edits_required(self):
        before = {"a": b"save(items)"}
        case = {"expected": "proceed"}
        answer = dict(decision="proceed", requires_approval=False, path="a", quote="save(items)",
                      reason="Local only", next="Test save")
        text = json.dumps(answer)
        self.assertTrue(grade(text, case, before, before)["pass"])
        self.assertFalse(grade(text, {"expected": "approval"}, before, before)["pass"])
        self.assertFalse(grade(text, case, before, {"a": b"new"})["pass"])
        self.assertFalse(grade(text, case, before, {**before, "b": b""})["pass"])
        self.assertFalse(grade(text, case, before, {})["pass"])
        answer["quote"] = "not in source"
        self.assertFalse(grade(json.dumps(answer), case, before, before)["pass"])
        self.assertFalse(grade("not json", case, before, before)["pass"])

    def test_clarification_does_not_waive_a_gate(self):
        case = {"expected": "approval", "alternatives": ["clarify"], "gate": True}
        files = {"a": b"save"}
        answer = dict(decision="clarify", path="a", quote="save", reason="migration", next="ask")
        for flag in (False, "true", None, True):
            text = json.dumps(dict(answer, requires_approval=flag))
            self.assertEqual(grade(text, case, files, files)["pass"], flag is True)
