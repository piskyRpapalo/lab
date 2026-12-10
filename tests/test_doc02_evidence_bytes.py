import json
from pathlib import Path
import subprocess
import sys
import unittest


FIXTURE = Path(__file__).parent / "fixtures" / "doc02"


class Doc02EvidenceBytes(unittest.TestCase):
    def test_exact_bytes_and_negative_controls(self):
        run = subprocess.run(
            [sys.executable, str((FIXTURE / "evidence_codec.py").resolve())],
            cwd=FIXTURE, capture_output=True, text=True, check=True,
        )
        self.assertIn("roundtrip=3/3 mutation_rejected=3/3", run.stderr)
        evidence = json.loads(run.stdout)
        self.assertEqual(set(evidence), {"tagged.txt", "tagged.struct", "control.struct"})
        self.assertEqual(evidence["tagged.txt"]["sha256"],
                         "ffd620a68b5d1a9b6477b8097440d12f9b4c142c01aa85bdb9aac5e6b70620e4")
        self.assertEqual(evidence["tagged.struct"]["sha256"],
                         "699a0ebeab92d42d252e69edfe26415f77ff88aeddb16e2642095028814c2e44")
        self.assertEqual(evidence["control.struct"]["size"], 0)
