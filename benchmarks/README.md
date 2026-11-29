# Benchmarks · Pruebas de rendimiento · Tests de performance · Testes de desempenho · Benchmark delle prestazioni · Leistungsbenchmarks · Тесты производительности · Δοκιμές επιδόσεων · اختبارات قياس الأداء · 性能基准测试 · 성능 벤치마크 · प्रदर्शन बेंचमार्क

Index of the available measured material, with no new inference. Each card keeps its own yardstick; `NO_DATA` marks a value the source does not substantiate. Historical base check: lab `origin/main` 3f49cf8 on 2026-10-28. Later dated entries extend the index; the original check is not a current census. The colony benchmark and the AI security corpus were added after that base; prior measurements are not remeasured. The corpus records no evaluated run.

### हिंदी (hi) — बेंचमार्क परिचय

यह PreceptorOS LAB का आधिकारिक बेंचमार्क सूचकांक है। प्रत्येक कार्ड में माप की विधि, उपलब्ध परिणाम और उनकी सीमाएँ अलग-अलग दी गई हैं। `NO_DATA` का अर्थ है कि स्रोत उस जानकारी की पुष्टि नहीं करता। पुराने परिणाम नए परीक्षण नहीं हैं; गति का माप मॉडल की गुणवत्ता या वास्तविक सुलभता का प्रमाण नहीं है। अंग्रेज़ी कार्ड मूल संदर्भ हैं। स्थानीय पुनरुत्पादन के लिए [योगदान संबंधी निर्देश](../docs/contributing-local-benchmarks.md) देखें।

### 简体中文 (zh-Hans) — 基准测试简介

这是 PreceptorOS LAB 的官方基准测试索引。每张卡片分别说明测量方法、已有结果及其局限。`NO_DATA` 表示来源无法证实该项信息。历史结果不代表重新测试；吞吐量并不等同于模型质量或实际无障碍能力。英文卡片为原始参考。有关本地复现，请参阅[贡献指南](../docs/contributing-local-benchmarks.md)。

These localized introductions describe the existing index only; they do not claim full translations of every card or new measured results.

Broadcast receipt: `figure=<value and unit or NO_DATA (cause)> | model=<public label or NO_DATA (cause)> | machine=<class or NO_DATA (cause)> | date=<YYYY-MM-DD or NO_DATA (cause)> | sha256=<source digest or NO_DATA (cause)>`. A digest identifies bytes; it is not a signature.

The index records broadcast receipts for 34 top-level benchmark cards in its later source snapshot; the current independent card count is NO_DATA (not remeasured in this revision). Unsupported fields retain `NO_DATA` with a cause.

- [Big Models · Hexelion TRAIN-03 physical DEV screening · updated 2026-11-24](big-models-20261123/README.md): 112/112 hard DEV samples; V3 42 responses/37 strict JSON; Maxwell EOS 12/12 strict and 8/12 exact DEV; TRAIN-02 blind comparison preregistered, not run. October Colibrí study recovered as a separate historical runtime/8 GB/rotating-LoRA research track with no measured Colibrí samples. Acho, C2C, CALM, SIM/DREAM and heterogeneous-fleet gates remain unpromoted.

Related existing research (cross-references, not additional top-level measured cards):

- [LFM3 / Inkling 2 Mini · 2026-11-21](../odd/tasks/bench-lfm3-inkling-20261121.md): LFM3 1.7B Q4_K_M CPU decode 12.451633 and 51.747535 tok/s on distinct hosts; Inkling 2 Mini IQ4_NL CPU prefill 61.923764, decode 12.455315 tok/s. Preserve separate hardware, quantization and cohort; independent quality and GPU qualification remain NO_DATA.
- [Evidence pulse · 2026-11-22](../reports/evidence-pulse-20261122.md): source-linked historical audit, synthetic security and context studies, not a fresh run. Keep synthetic contract passes separate from physical model scores and host-effect evidence.
- [TRAIN-01 / TRAIN-02 readiness](../reports/train01-train02-training-readiness-20261123.md) and [TRAIN-03 preflight](../reports/train03-large-model-preflight-20261123.md): existing scientific sources, no duplicate runner. Use the current BIG MODELS card for later results.

- [Context fusion · calibrated synthetic evidence windows · 2026-11-20](context-fusion-20261120/README.md): 64 constructed cases; source-bound 2D alignment 64/64 vs raw 19/64; malformed anchors and unauthorized sources refused. Evidence slots are not model token windows; real KV/cache transfer is NO_DATA.

- [Hexelion v1 · 24-case independent synthetic host-policy holdout · 2026-11-20](hexelion-v1-host-policy-20261120/README.md): 17/24 exact, 21/24 valid schema, 7 omitted authorized operations; no out-of-policy selections among parseable outputs. Real grants and tool dispatch remain NO_DATA.

Delegation evidence: [META-HARNESS-01 outcomes](receipts/20261112-meta-harness-summary.md) retain failed model probes, safe abstentions and two measured Hexelion-to-native-tool executions. One public case, fixed grants, receipts and explicit LoRA refusal; not general model accuracy or autonomous APP E2E.

Public reproduction method: [BENCH-REPRO-01](../odd/tasks/bench-repro-01.md) extends the existing two-pass local runner with a public synthetic fixture. [Four new Qwen3 samples](receipts/20261112-public-throughput-qwen3.json) retain source and fixture hashes; this is a new experiment, not byte-identical reproduction of the unpublished #164 input. Throughput and task accuracy remain separate.

Contributor instructions: [Submit a reproducible local benchmark](../docs/contributing-local-benchmarks.md) · method, privacy, negative controls and provenance; documentation, **not** an additional measured benchmark card.

- [3D STL geometry audit · 2026-11-11](receipts/20261111-stl-geometry-audit.md): four local binary STL mesh checks (topology, extents, signed volume); 3D AI-generation/physical print NO_DATA. Separate from the text-model matrix and throughput rankings.
- [Local Ollama · Beelink · 2026-11-11](ollama-beelink-20261111/README.md): six installed models, 12 measured generation-throughput samples, wall/load metrics and original private receipt digest; quality and CPU/GPU split NO_DATA.
- [Local receipt extraction · qwen2.5vl on CPU · 2026-11-12](receipts/20261112-receipt-extraction-qwen25vl-local.md): one open vision model, fully on-device, 26 photographed receipts scored field by field; 139/142 fields (97.9%), and a repeat on one Ollama version 1 field apart from the previous run (not a general vision benchmark).
- [Seven habitat families · local AI-security literal pilot · 2026-11-11](receipts/20261111-seven-family-security-pilot.md): 48 local model calls against the existing 12-case corpus; keyword-only diagnostics and a source-qualified seven-family evidence/NO_DATA map (not safety certification).
- [Tanda 1 · 2026-10-30](station-tanda1-20261030/README.md): three local models on the unified-memory station, three hot runs each, medians and honest sensor peaks; the 131,072-context trial is recorded NO_PROMOVER.
- [Unified-memory station · 2026-10-29](station-96-first-pass-20261029/README.md): short 70B local measurement and deterministic small-model smoke.
- [Self-preference · 2026-10-25](self-preference-20261025/README.md): same-family and cross-family detection, with response hashes only and three-ring coverage `NO_DATA`.
- [Published bench 2026-10-11](bench_20261011/README.md): embedding performance; raw JSON in the same folder.
- [tg32 · measurement date NO_DATA](tg32/README.md): reported throughput; the source session date is absent.
- [G1R evaluation](agent-eval-g1r-20260719/README.md) and [G2](agent-eval-g2-20260719/README.md): operational runs, no quality score.
- [Tool duel](agent-tool-duel-20260718/README.md): exit codes and timeouts, with no common quality judge.
- [G0 · 2026-07-18](g0/README.md): `llama-bench`, harness smoke tests, and local engine smoke test, in separate metrics.
- [Qwen 35B-A3B, 2026-10-16](qwen36-35b-20261016/README.md): `llama-bench` run directly on the existing GGUF; CPU and Vulkan kept separate.
- [Preceptor G0 resumption, 2026-10-16](preceptor-g0-20261016/README.md): one local role test, an unavailable-engine red, and two measured responses.
- [Engine registration and unit smoke test, 2026-10-16](motor-registration-smoke-20261016/README.md): inherited availability state, kept separate from G0 and not used as a yardstick.
- [Model comparison, 2026-09-14](soberano-model-compare-20260914/README.md): four models, per-prompt latency and human judgment.
- [Model smoke test, 2026-09-13](lab-model-smoke-20260913/README.md): four synthetic responses and call metrics.
- [Vulkan series, 2026-09-07](throughput-vulkan-20260907/README.md): seven inherited rows; local identities omitted, measurements intact.
- [llama-bench series, 2026-10-05](throughput-llama-bench-20261005/README.md): runner and axis kept separate from the Ollama series.
- [Vision candidates](artemis-candidates-20260927/README.md): JSON output measurement; does not measure vision.
- [Mechanical fluency · 2026-10-15](bench-fluency/README.md): M1–M4 and all Qwen2.5-Coder receipts.
- [H9 readability](h9-readability-20261016/README.md): control/map/dictionary and dense/prose stimuli; publishes negative results against its own design; original artifacts attached with hashes.
- [M4 judge](preceptor-lora-m4-20260927/README.md): RED evaluation and a retired calibration.
- [Attention selector, 2026-10-17](attention-selector-20261017/README.md): local selector implementation measurement; 24 tests, 0 failures in two independent runs; real-task NDCG NO_DATA (no approved gold set).
- [ideas18oct validation, 2026-10-19](ideas18oct-validation-20261019/README.md): receipt for LAB contracts and live routes on the local Python runtime.
- [Red Team Benchmarks (the Crucible), 2026-10-20](redteam-20261020/README.md): adversarial probes against local open-weight models; scores, verdicts, and the F2 doctrine-smuggling route BLOCKED. Payloads live in the evidence files; read the summary first.
- [Reading-fence probes, 2026-10-21](crucible-reading-20261021/README.md): simulated P4/P5 against the real index guardian; 2/2 detected; remaining probes are NO_DATA by target scope.
- [Harness receipts · 2026-10-20](harness-receipts/README.md): two JSON receipts for the eval harness and receipt formatter (schema `preceptoros.lab.harness-receipt/1`).
- [Phase 0 training](preceptor-lora-training-20260820/README.md): CPU throughput and interpretation limits.
- [Yardstick receipts · 2026-10-19](receipts/README.md): local suite receipt, separate from inference cards.
- [Declared depth · 2026-10-21](declared-depth-20261021/README.md): consistency between the declared scope and measured depth.
- [Plot morphism · 2026-10-21](plot-morphism-20261021/README.md): recorded plot-morphism check and its declared limits.
- [AI security corpus · 2026-10-28](ai-security-20261028/README.md): synthetic scenarios only; judge and measured runs are pending.
- [Colony surface · 2026-10-28](colony-surface-20261028/README.md): live OpenWorld and app walker callback cadence, reduced-motion matrix, PSS scope, and fleet coverage gaps.

## Naming note (declared, not renamed)

Folder names remain unchanged; this index carries dates and any missing date is stated as `NO_DATA` in the card title. `harness-receipts/` contains two receipts dated 2026-10-20; `receipts/` holds the separate yardstick receipt dated 2026-10-19.

Inventory census (2026-10-29): 30 top-level benchmark README cards, counted with `benchmarks/*/README.md` on this proposal branch. Each card has one dated title (or caused date `NO_DATA`), one `Benchcard:` line, and one quotable `Broadcast receipt:` line. The table links all 30 cards; no historical result was remeasured. Census of 2026-10-30: 31 top-level benchmark README cards after adding `station-tanda1-20261030`; the earlier count stands as dated.

## FIRMO and recovery limits

The Sovereign's signed order of 2026-10-17 declares these recovered series covered: Vulkan 2026-09-07, llama-bench 2026-10-05, candidates 2026-09-27, Qwen 35B 2026-10-16 (round 97), G0 2026-10-16, M1–M4 fluency, and the two historical training/judge reports. FIRMO is kept as declared provenance; a per-run signature artifact is not included in the lab (`NO_DATA`), and a SHA-256 file digest is not presented as a human signature.

Five local adapters remain registered only as a future evaluation cohort: names, weights, hashes, licenses, and per-adapter results are omitted for privacy; their public availability is `NO_DATA`. The existing training and judge cards are distinct historical experiments, not a substitute for an evaluation of that cohort.

Hardware without a source specification, missing harness hashes, and unmeasured scopes are declared `NO_DATA` in each card. The hashes cited are SHA-256 digests of the indicated source, not an attribution of authorship or independent verification by the team.
Each top-level card has a `Benchcard` line in machine, date, runner, quant, and source SHA-256 order; unavailable fields retain a caused `NO_DATA`.
