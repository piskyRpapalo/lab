# PreceptorOS Lab

**Local First · Autonomous Energy**

Public benchmark evidence for local software and specialized AI, including execution efficiency, quality, latency and energy measurements where attributable to a workload.

## Benchmarks · Pruebas de rendimiento · Tests de performance · Testes de desempenho · Benchmark delle prestazioni · Leistungsbenchmarks · Тесты производительности · Δοκιμές επιδόσεων · اختبارات قياس الأداء · 性能基准测试 · 성능 벤치마크 · प्रदर्शन बेंचमार्क

[Explore the full benchmark index](benchmarks/README.md)

## Selected research milestones

| Study | Measured result and scope |
| --- | --- |
| [Context fusion — 2026-11-20](benchmarks/context-fusion-20261120/README.md) | 64/64 calibrated vs 19/64 unaligned retrievals; controlled synthetic fixture, not model inference or KV fusion. |
| [Local receipt extraction — 2026-11-12](benchmarks/receipts/20261112-receipt-extraction-qwen25vl-local.md) | 139/142 fields correct (97.9%); contributor-reported CPU run on 26 receipts, labels not independently checked. |
| [Local Qwen 35B-A3B throughput — 2026-10-16](benchmarks/qwen36-35b-20261016/README.md) | Generation: 20.760 tok/s Vulkan vs 2.114 tok/s CPU; two repetitions per backend, not a quality or energy measurement. |

Each result preserves its date, hardware class, method, baseline, sample size, units and limitations where recorded. Synthetic checks are not production results; throughput does not establish model quality.

Autonomous Energy is an engineering goal. A rack reading, a device rating or a digest does not prove the energy consumed by a particular run or its solar origin. Unmeasured claims are recorded as `NO_DATA` with a cause.

## Reproduce the work

- [Benchmark index](benchmarks/README.md) — canonical source of published benchmark cards.
- [Local benchmark methodology](docs/contributing-local-benchmarks.md) — reproducibility and privacy.
- [Energy measurement contract](ENERGY_BUDGET.md) — metric definitions and evidence limits.

Private data and operational state are not part of this portfolio.

[PreceptorOS website](https://preceptoros.org/) · [David Pecero Caballero](https://github.com/piskyRpapalo)

**Measured or NO_DATA.**

## License

Apache-2.0 (see [LICENSE](LICENSE)).
