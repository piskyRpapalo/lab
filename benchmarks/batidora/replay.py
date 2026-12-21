"""Reproduce the sequence of test IDs without running the test suite."""

import argparse
import hashlib
import json
from pathlib import Path

from .guard import scan, inspect


def wire(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


def digest(state):
    return hashlib.sha256(wire(state)).hexdigest()


def snapshot(rev, state):
    return {"rev": rev, "full": state, "digest": digest(state)}


def changes(rev, old, new):
    return {
        "rev": rev,
        "base": digest(old),
        "digest": digest(new),
        "drop": sorted(old.keys() - new.keys()),
        "put": {key: value for key, value in new.items() if old.get(key) != value},
    }


class Receiver:
    """Atomic replacement. Once a gap is detected, only a new snapshot can recover."""

    def __init__(self):
        self.rev = -1
        self.state = {}
        self.stale = True
        self.last = None

    def apply(self, frame):
        try:
            rev = frame["rev"]
            if type(rev) is not int or rev < 0:
                raise ValueError
            if rev == self.rev and frame == self.last and not self.stale:
                return "DUPLICATE"
            if rev <= self.rev:
                raise ValueError
            if set(frame) == {"rev", "full", "digest"}:
                if type(frame["full"]) is not dict:
                    raise ValueError
                candidate = frame["full"].copy()
                status = "SNAPSHOT"
            elif set(frame) == {"rev", "base", "digest", "drop", "put"}:
                if (
                    self.stale
                    or rev != self.rev + 1
                    or frame["base"] != digest(self.state)
                ):
                    raise ValueError
                drop, put = frame["drop"], frame["put"]
                if (
                    type(drop) is not list
                    or type(put) is not dict
                    or set(drop).intersection(put)
                ):
                    raise ValueError
                candidate = self.state.copy()
                for key in drop:
                    del candidate[key]
                candidate.update(put)
                status = "DELTA"
            else:
                raise ValueError
            if not all(
                type(k) is str and k and type(v) is str for k, v in candidate.items()
            ):
                raise ValueError
            if digest(candidate) != frame["digest"]:
                raise ValueError
            self.last = json.loads(wire(frame))
        except (ValueError, KeyError, TypeError):
            self.stale = True
            return "RESYNC"
        self.state, self.rev, self.stale = candidate, rev, False
        return status


def manifest(tests):
    return {name: digest(dict(checks)) for name, checks in tests.items()}


def compare(a, b):
    # Derive the report and the replay from the very same reads.
    left, right = scan(a), scan(b)
    report = inspect(left, right)
    old, new = manifest(left[1]), manifest(right[1])
    receiver = Receiver()
    start, end = snapshot(0, old), snapshot(1, new)
    patch = changes(1, old, new)
    receiver.apply(start)
    if receiver.apply(patch) != "DELTA" or receiver.state != new:
        raise ValueError("state mismatch")
    gap = Receiver()
    gap.apply(start)
    lost = gap.apply(changes(2, old, new))
    recovered = gap.apply(snapshot(2, new))
    if lost != "RESYNC" or recovered != "SNAPSHOT" or gap.state != new:
        raise ValueError("recovery failed")
    report.update(
        added=sorted(new.keys() - old.keys()),
        kept=len(old.keys() & new.keys()),
        full=len(wire(end)),
        delta=len(wire(patch)),
        exact=True,
        gap=lost,
        recovery=recovered,
    )
    return report


def render(before, after):
    data = [compare(before, after), compare(after, before)]
    if (
        data[0]["baseline"] != data[1]["candidate"]
        or data[0]["candidate"] != data[1]["baseline"]
    ):
        raise ValueError("inputs changed during comparison")
    encoded = json.dumps(data, ensure_ascii=True).replace("<", r"\u003c")
    return (
        Path(__file__)
        .with_name("view.html")
        .read_text(encoding="utf-8")
        .replace("__REPORT__", encoded)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline", type=Path)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    html = render(args.baseline, args.candidate)
    with args.output.open("x", encoding="utf-8") as out:
        out.write(html)
