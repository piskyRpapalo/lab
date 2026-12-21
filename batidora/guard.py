"""Static check over two directories of Python tests. No imports of candidate code."""

import ast
import collections
import hashlib
import json
import os
import stat
import sys
from pathlib import Path


def scan(folder):
    files, tests, skipped = {}, {}, set()
    budget = 2000000

    def fail(err):
        raise err

    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("root")
    for root, dirs, names in os.walk(folder, onerror=fail):
        if any((Path(root) / d).is_symlink() for d in dirs):
            raise ValueError("link")
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            path = Path(root) / name
            key = path.relative_to(folder).as_posix()
            if not stat.S_ISREG(path.lstat().st_mode) or len(files) >= 128:
                raise ValueError("file")
            with path.open("rb") as f:
                raw = f.read(min(262144, budget) + 1)
            if len(raw) > 262144 or len(raw) > budget:
                raise ValueError("size")
            budget -= len(raw)
            tree = ast.parse(raw, filename=key)
            compile(tree, key, "exec", dont_inherit=True)
            files[key] = (
                hashlib.sha256(raw).hexdigest(),
                hashlib.sha256(ast.dump(tree).encode()).hexdigest(),
            )

            def visit(body, prefix):
                classes = set()
                for node in body:
                    if isinstance(node, ast.ClassDef):
                        if node.name in classes:
                            raise ValueError("duplicate_class")
                        classes.add(node.name)
                        visit(node.body, prefix + node.name + ".")
                    if not isinstance(
                        node, (ast.FunctionDef, ast.AsyncFunctionDef)
                    ) or not node.name.startswith("test"):
                        continue
                    ident = key + "::" + prefix + node.name
                    if ident in tests:
                        raise ValueError("duplicate_test")
                    checks = collections.Counter()
                    for child in ast.walk(node):
                        if isinstance(child, ast.Assert):
                            checks[ast.dump(child)] += 1
                        if isinstance(child, ast.Call):
                            attr = getattr(
                                child.func, "attr", getattr(child.func, "id", "")
                            )
                            if attr.startswith("assert") or attr in ("raises", "fail"):
                                checks[ast.dump(child)] += 1
                        if isinstance(child, (ast.Name, ast.Attribute)) and getattr(
                            child, "id", getattr(child, "attr", "")
                        ) in (
                            "skip",
                            "skipIf",
                            "skipUnless",
                            "skipTest",
                            "xfail",
                            "expectedFailure",
                        ):
                            skipped.add(ident)
                    tests[ident] = checks

            visit(tree.body, "")
    return files, tests, skipped


def digest(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def inspect(before, after):
    a, x, u = before
    b, y, v = after
    if not x:
        raise ValueError("empty_baseline")
    issues = {
        "removed": sorted(x.keys() - y.keys()),
        "skipped": sorted(v - u),
        "assertions_changed": sorted(k for k in x.keys() & y.keys() if x[k] - y[k]),
        "files_changed": sorted(
            k for k in a.keys() | b.keys() if a.get(k, (0, 0))[1] != b.get(k, (0, 0))[1]
        ),
    }
    state = (
        "BLOCK"
        if issues["removed"] or issues["skipped"]
        else "REVIEW"
        if any(issues.values())
        else "UNCHANGED"
    )
    return dict(
        schema="owner.test-review/1",
        state=state,
        baseline=digest(a),
        candidate=digest(b),
        counts=[len(x), len(y)],
        issues=issues,
        executed=False,
        deploy=False,
    )


def safe(before, after):
    try:
        return inspect(scan(Path(before)), scan(Path(after)))
    except (
        SyntaxError,
        ValueError,
        TypeError,
        OSError,
        RecursionError,
        OverflowError,
        UnicodeError,
        MemoryError,
    ) as exc:
        return dict(
            schema="owner.test-review/1",
            state="NO_DATA",
            cause=type(exc).__name__,
            executed=False,
            deploy=False,
        )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("guard.py BASE_DIR CANDIDATE_DIR")
    result = safe(*sys.argv[1:])
    print(json.dumps(result, sort_keys=True))
    sys.exit({"UNCHANGED": 0, "REVIEW": 1, "BLOCK": 2, "NO_DATA": 3}[result["state"]])
