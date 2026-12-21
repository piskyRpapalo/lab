import tempfile
import unittest
from pathlib import Path
from benchmarks.batidora.guard import safe
from benchmarks.batidora.replay import Receiver, snapshot, changes, render, compare


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.r = Receiver()
        self.a = {"a": "x", "b": "y"}
        self.b = {"b": "z", "c": "v"}
        self.assertEqual(self.r.apply(snapshot(0, self.a)), "SNAPSHOT")

    def test_exact_and_duplicate(self):
        packet = changes(1, self.a, self.b)
        self.assertEqual(self.r.apply(packet), "DELTA")
        self.assertEqual(self.r.apply(packet), "DUPLICATE")
        self.assertEqual(self.r.state, self.b)

    def test_gap_requires_snapshot(self):
        self.assertEqual(self.r.apply(changes(2, self.a, self.b)), "RESYNC")
        self.assertEqual(self.r.apply(changes(1, self.a, self.b)), "RESYNC")
        self.assertEqual(self.r.state, self.a)
        self.assertEqual(self.r.apply(snapshot(2, self.b)), "SNAPSHOT")
        self.assertFalse(self.r.stale)
        self.assertEqual(self.r.state, self.b)

    def test_bad_frame_never_partially_applied(self):
        for fault in [
            dict(drop=["a", "missing"]),
            dict(base="wrong"),
            dict(digest="wrong"),
            dict(rev=True),
            dict(put=None),
            dict(drop=["c"]),
            dict(extra=1),
        ]:
            r = Receiver()
            r.apply(snapshot(0, self.a))
            self.assertEqual(r.apply({**changes(1, self.a, self.b), **fault}), "RESYNC")
            self.assertEqual(r.rev, 0)
            self.assertEqual(r.state, self.a)

    def test_rollback_and_conflict(self):
        self.r.apply(changes(1, self.a, self.b))
        for packet in [snapshot(1, self.a), snapshot(0, self.a)]:
            self.assertEqual(self.r.apply(packet), "RESYNC")
            self.assertEqual(self.r.state, self.b)


class GuardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.a, self.b = (Path(temp.name) / name for name in ("a", "b"))
        self.a.mkdir()
        self.b.mkdir()
        self.source = "def test_one(): assert n == 1\n"
        (self.a / "test.py").write_text(self.source)

    def test_changed_assertion_skip_and_deletion(self):
        for text, state in [
            (self.source + "# ok", "UNCHANGED"),
            ("", "BLOCK"),
            ("@skip('x')\n" + self.source, "BLOCK"),
            (self.source * 2, "NO_DATA"),
            ("def test_one(): pass", "REVIEW"),
            ("?", "NO_DATA"),
        ]:
            (self.b / "test.py").write_text(text)
            self.assertEqual(safe(self.a, self.b)["state"], state)

    def test_report_and_escaping(self):
        (self.b / "test.py").write_text(self.source + "def test_two(): pass\n")
        (self.b / "<img>.py").write_text("raise RuntimeError()")
        self.assertEqual(compare(self.a, self.b)["counts"], [1, 2])
        self.assertEqual(compare(self.b, self.a)["state"], "BLOCK")
        html = render(self.a, self.b)
        self.assertNotIn("<img>.py", html)
        self.assertNotIn("__REPORT__", html)
