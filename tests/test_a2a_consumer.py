"""Check both evidence reads in the guide without an SDK, server or network."""
import ast
import copy
import importlib.util
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

from jsonschema import Draft202012Validator, FormatChecker, ValidationError


ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "spec/a2a-consumer.md"
VECTORS = ROOT / "test-vectors"


def load_example():
    # Select only the summary helpers and the two actual result assignments.
    # The guide's imports and networking code stay out of this offline test.
    code = GUIDE.read_text(encoding="utf-8").split("```python\n", 1)[1].split("\n```", 1)[0]
    tree = ast.parse(code, filename=str(GUIDE))
    scope = dict(json=json, Path=Path, Draft202012Validator=Draft202012Validator,
                 FormatChecker=FormatChecker)
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REQUIRED_NOTICES":
            scope["REQUIRED_NOTICES"] = ast.literal_eval(node.value)
        if isinstance(node, ast.FunctionDef) and node.name in {"validate_summary", "load_evidence_validator"}:
            exec(compile(ast.Module([node], []), str(GUIDE), "exec"), scope)
    client = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "run_client")
    reads = {}
    for node in ast.walk(client):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in {"fp_summary", "cmp_summary"}:
                if name in reads:
                    raise AssertionError(f"Ambiguous evidence read for {name}")
                reads[name] = compile(ast.Module([node], []), str(GUIDE), "exec")
    return scope, reads


class ConsumerEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope, cls.reads = load_example()
        cls.scope["evidence_validator"] = cls.scope["load_evidence_validator"](ROOT)
        spec = importlib.util.spec_from_file_location(
            "registration", VECTORS / "registration/check_registration.py"
        )
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        cls.notices = [*checker.REQUIRED_SENTENCES, checker.AGENT_SENTENCE]

    def read(self, name, data):
        task = object()
        output = io.StringIO()
        inputs = {"extract_artifact_data": lambda t: data if t is task else None}
        if name == "fp_summary":
            inputs["fp_resp"] = SimpleNamespace(task=task)
        else:
            inputs["task"] = task
        with redirect_stdout(output):
            exec(self.reads[name], self.scope, inputs)
        return inputs[name], output.getvalue()

    def test_envelope_and_summary(self):
        for name, fixture in [("fp_summary", "fingerprint-single"), ("cmp_summary", "compare-no-match")]:
            with self.subTest(fixture=fixture):
                summary = json.loads((VECTORS / f"evidence/positive/{fixture}.json").read_bytes())
                data = dict(summary, requiredNotices=self.notices.copy(), outboundContact="disabled")
                before = copy.deepcopy(data)
                result, output = self.read(name, data)
                self.assertEqual(result, summary)
                self.assertEqual(data, before)
                for notice in [*self.notices, summary["notice"]]:
                    self.assertIn(notice, output)

                for key in ("requiredNotices", "outboundContact"):
                    incomplete = data.copy()
                    del incomplete[key]
                    with self.assertRaises(ValueError):
                        self.read(name, incomplete)
                for change in (dict(requiredNotices=self.notices[::-1]), dict(outboundContact="enabled")):
                    with self.assertRaises(ValueError):
                        self.read(name, dict(data, **change))
                other = "fp_summary" if name == "cmp_summary" else "cmp_summary"
                with self.assertRaises(ValueError):
                    self.read(other, data)
                for change in (dict(unexpected=True), dict(notice="changed")):
                    with self.assertRaises(ValidationError):
                        self.read(name, dict(data, **change))
