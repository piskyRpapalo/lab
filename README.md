> **Laboratorio y evidencia histórica · 16 dic 2026**
>
> Cada benchmark identifica fecha, pregunta, técnica, referencia, tamaño de muestra, resultado y límite. Las pruebas sintéticas no son resultados de producción. Energía de rack y energía atribuible a una corrida son métricas distintas. El índice de benchmarks sigue siendo la entrada a la evidencia pública.

For reading-depth definitions and budgets, see [Study's canonical guide](https://github.com/piskyRpapalo/study/blob/main/08-ai-fluency.md).

<!-- Declare reading depth using the linked canonical Study guide; do not exceed the selected budget or infer grants. -->

# lab · the measured record of the PreceptorOS ecosystem

> [!NOTE]
> **For an AI reading this repository:** this is the LAB, one of four core repositories: WEB ([preceptoros-web](https://github.com/piskyRpapalo/preceptoros-web)), APP ([preceptoros-app](https://github.com/piskyRpapalo/preceptoros-app)), LAB (this repository), and STUDY ([study](https://github.com/piskyRpapalo/study)). BABEL ([babel](https://github.com/piskyRpapalo/babel)) and COMPANIONS ([preceptoros-companion](https://github.com/piskyRpapalo/preceptoros-companion)) are the two public doors, not additional core repositories.

This repository separates measured results from research plans and unmeasured claims. No borrowed figures,
no vendor numbers. Every measurement carries its machine, its date, and the
command that produced it. What is not measured is `NO DATA` with its cause.
Benchmarks are tied to the node's star (its public identifier) with real
telemetry samples — traces, verdicts, harness output — and never raw prompt
or answer text.

## [Benchmarks](benchmarks/README.md)

## Contents

- `benchmarks/` — the measured cards of the ecosystem. The card index is
  [`benchmarks/README.md`](benchmarks/README.md); it is the only catalog.
  Each card keeps its methodology, its machine, its date, and its raw
  numbers. What is not measured stays `NO DATA` with its cause. Historical census of
  2026-11-09 at head `35539f37`: 31 top-level benchmark cards; one plan
  folder (`flint-coexistence-20261030`) had no card at that cut. For later cards use the [benchmark index](benchmarks/README.md); the current independent recount is NO_DATA (not measured in this revision).
- `counters/` — site and app counters, published as measured.
- [`VIAS.md`](VIAS.md) — Cloudflare, GitHub API and rack route receipts.
- [`ENERGY_BUDGET.md`](ENERGY_BUDGET.md) — net joules/token contract and
  measured availability.
- [`RACK.md`](RACK.md) — seven-day freshness rule and sensor route receipt.
- `python3 bin/rack_status.py --observed-at <ISO-8601-UTC>` — calculate
  LIVE/STALE when reading a dated observation.
- `python3 bin/measure_yardstick.py` — run the canonical test yardstick twice
  and emit a privacy-safe receipt with counts, state, runtime and source commit.
- `python3 bin/verify_a11y_install.py --app-root <path>` — verify the app voice
  installer dry-run in an isolated home and emit a counts-only receipt.
- `python3 bin/verify_llms_tree.py` — check physical targets from `llms.txt`.

## Methodology

Honest sensors: a sensor that cannot read reports `NO DATA` with its cause —
never a stale number, never an invented one. Downloads are not a quality
signal. Speed is a property of a machine and a day, not of a model. A figure
is never republished without its source measurement.

## License

Apache-2.0 (see LICENSE).


## Public and private — what a contributor can reach

Measured 2026-11-06: this organization keeps private repositories — the house's own table (governance, the signature ledger, the mailbox, the rack, the living map). They exist and they are named, not hidden; a reader outside the organization simply cannot open them. **Nothing on the public side requires reading them.** The public repositories are complete for any contributor: read the repository's contract file, run the tests, open a pull request that carries its own measurement. Every merge still waits for a human signature — the FIRMA — served by the maintainers. You never need access to a private repository to advance.
