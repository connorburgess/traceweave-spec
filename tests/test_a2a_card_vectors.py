import importlib.util
from pathlib import Path
import unittest

from tools.validate import ROOT, run_checker


def _load_checker_module():
    path = ROOT / "test-vectors" / "a2a" / "check_a2a_card.py"
    spec = importlib.util.spec_from_file_location("check_a2a_card", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class A2ACardVectorsTests(unittest.TestCase):
    def test_a2a_card_checker_exits_zero(self):
        code, output = run_checker(
            ["test-vectors/a2a/check_a2a_card.py", "--verbose"], cwd=ROOT
        )
        self.assertEqual(code, 0, output[-2000:])

    def test_positive_and_negative_vector_counts_and_notice(self):
        chk = _load_checker_module()
        pos_count, neg_count = chk.check_all(verbose=False)
        self.assertEqual(pos_count, 3)
        self.assertEqual(neg_count, 14)

        # Verify positive vectors exist under expected names
        pos_names = {p.name for p in Path(chk.POSITIVE_DIR).glob("*.json")}
        self.assertEqual(
            pos_names,
            {
                "card-pinned.json",
                "card-rotated-dual-signed.json",
                "card-jcs-unicode-edge.json",
            },
        )

        # Verify every negative vector rejects with mandatory CARD_SIGNATURE_NOTICE
        for path in sorted(Path(chk.NEGATIVE_DIR).glob("*.json")):
            vec = chk.parse_json_strict(path.read_text(encoding="utf-8"))
            res = chk.verify_agent_card(
                vec["card"],
                pinned_key_sha256=vec["pinnedKeySha256"],
                previous_key_sha256=vec.get("previousKeySha256"),
            )
            self.assertFalse(res["valid"], path.name)
            self.assertEqual(res["error"], vec["expected"]["error"], path.name)
            self.assertEqual(res["notice"], chk.CARD_SIGNATURE_NOTICE, path.name)


if __name__ == "__main__":
    unittest.main()
