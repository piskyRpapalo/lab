# Batidora · offline test review

Compare two **trusted, stable copies** of Python test directories with the same interpreter. Run from the repository root with Python 3.10 or later. No third-party packages are needed.

```sh
python3 -m unittest tests.test_batidora
python3 -m benchmarks.batidora.replay before/tests after/tests review.html
python3 -m benchmarks.batidora.guard before/tests after/tests
```

Open the new HTML file locally to reverse the comparison, inspect changed IDs and view the gap recovery result. Keep the report private. It embeds file names, test IDs and digests. It makes no network requests. The output path must not exist.

## What is measured

The scanner parses Python without importing the compared modules. It counts statically named test functions and methods and hashes the multiset of detected assertions per ID. The report compares the byte lengths of a full manifest and a single update from a shared baseline, including revision and integrity fields. Both use compact, uncompressed UTF-8 JSON. Initial sync, retransmission, transport framing and compression are excluded. Results depend on the input and Python AST version.

A receiver validates both the previous state and reconstructed digest before replacing any state. A gap requires a newer full snapshot. The report also exercises a synthetic missing revision. Digests detect inconsistencies and do not authenticate senders.

## Limits

The guard returns 0 for unchanged syntax trees, 1 for review, 2 for missing IDs or a newly detected skip inside a test, and 3 for unavailable input. Empty baselines with no test IDs are rejected. The interactive report requires a nonempty baseline in both directions. An assertion change warrants inspection, including when a check got stronger. This does not measure runtime coverage, dynamic discovery or production performance. Nothing grants permission to run or deploy a change.

Each input is limited to 128 Python files, 256 KiB per file and 2,000,000 bytes total. Use isolated copies. Parsing is not a sandbox for hostile input. Do not copy production data into the repository.
