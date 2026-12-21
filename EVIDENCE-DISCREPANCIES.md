# 跨文件数字 / 口径 / 状态核对记录

核对原则：表格、正文、日志三处互相对照；发现不同就记录文件和两个数。以下均以本包内原始文件为准，
未改写任何原始证据文件。

## 1. CPU I-cache 容量：4 KiB 与 16 KiB 冲突

- 正确口径：`release/SPEC.json` 第 54 行 `"cache_profile_kib": 4`（硬件 VexRiscv_Full_4k，4 KiB I/D cache）。
  `cpu/submission/report/REPORT.md` 第 8、265、281 行也写 **4 KiB**。
- 冲突口径：`cpu/submission/report/REPORT.md` 第 192 行写“代码布局/**16 KiB** I-cache 填充”；
  `cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17/README.md` 第 33 行写
  “on this **16 KiB** I-cache RV32IM target”。
- 影响：`no_q5_fast` 的 I-bus 4.905 MB 与 cycles 反超 baseline 的实验数据和结论不变；但解释中的 cache 容量
  应为 **4 KiB**，16 KiB 是笔误，复核时可能被追问。

## 2. GPU trace 矩阵与 full1000 RTL 的基线周期 / 几何平均不一致

- 文件 A：`gpu/optimizations/p2-gpu-fast-numeric/results/full1000-metrics.json`
  `summary.baseline_cycles_total = 179,371,840`，`optimized_cycles_total = 115,586,893`，
  `speedup_geomean_all = 1.3136769245×`（`GPU-FINAL-REPORT.md` 第 49 行同）。
- 文件 B：`gpu/optimizations/p3-gpu-fast-numeric/results/trace-matrix-baseline.json`
  `summary.total_rtl_cycles = 179,353,702`（优化后 `trace-matrix-optimized.json` = 115,586,893，与 A 相同）。
  `trace-matrix-comparison.json` 给出 `speedup_geomean_all = 1.3135392118×`，并注明
  “**90 protocol-case records differ slightly from frozen baseline cycles (~0.5%)** while instructions and outputs match”。
- 逐条核对：1000 条中恰好 90 条基线周期不同（P1/P2/P3 各 30 条，ordinal 300–329 等协议题），
  差值合计 **-18,138 cycles**（trace 比 full1000 少）；优化后 1000 条完全相同。
- 与正文冲突：`gpu/evidence/GPU-FINAL-REPORT.md` 第 51 行称 trace 矩阵“逐题 cycles/instructions 与早期边界结果
  1000/1000 相同（**0 差异**）”，并在同一段给出 RTL 边界 geomean **1.31354×**，与第 49 行 **1.31368×** 并存。
- 影响：GPU D.1 无论用 1.31368×（RTL full1000）还是 1.30768×（门级全量矩阵）都 ≥5%，得分等级不变；
  但“0 差异”表述应改为“优化后 0 差异；基线 90 条协议题因边界差异合计差 18,138 cycles（约 0.01%）”，
  或在报告中明确两个口径。

## 3. GPU 汇总报告中对 CPU 进度的过期表述

- `gpu/evidence/GPU-FINAL-REPORT.md` 第 269 行仍写“CPU 布线后网表全量 1000 题矩阵仍未完成
  （A2 四处矩阵仍不能宣称全满）”。
- 最新事实：CPU 提交 `ec605bf`（2026-12-20）完成最终 A2 网表 1000 题双臂门级矩阵；
  `cpu/submission/results/submission_verification.json` 中 `routed_gate_cpu_1000_golden_match=true`、
  `routed_gate_vs_rtl_all_1000_identical=true`、`all_pass=true`；
  `cpu/optimizations/p3-cpu-fast-numeric/results/cpu-1000-gate/cpu-1000-gate.json` 双臂各 1000/1000。
- 影响：属于 GPU 报告生成日期（2026-12-18）早于 CPU 收口（2026-12-20）的过期状态表述，与数字正确性无关；
  评分按最新文件与 git 提交记录判定。

## 4. CPU NanoChat 指令/总线数字的两种构建口径（相差 1 条指令）

- one-shot RTL 日志 `cpu/optimizations/p3-cpu-fast-numeric/results/baseline-cpu-rtl.txt` /
  `optimized-cpu-rtl.txt`：`instructions=0:6810188 → 0:6472185`，`ibus 3,691,136 → 1,118,752`，
  `dbus 1,783,852 → 1,642,764`（`REPORT.md` D.5 使用这组）。
- 交互 RTL 消融 `cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17/interactive_ablations.json`：
  `instructions 6,810,187 → 6,472,184`，`ibus 4,061,984 → 1,015,872`，`dbus 1,765,260 → 1,693,676`
  （`REPORT.md` B2.2/D.4 使用这组）。
- 两者是不同构建（one-shot 与交互 prompt/流式代码布局不同），报告分别在 D.5 与 B2.2/D.4 标注了对应文件；
  但同一份报告里相差 1 条指令容易被误认为笔误，引用时应带上“one-shot/交互”口径。

## 5. 已核对、属于不同范围/版本而非矛盾的数值

- GPU P3-only 1000 条 RTL geomean **1.25750×**（`gpu/optimizations/p3-gpu-fast-numeric/results/metrics.json`），
  最终 P3+P2 源 full1000 RTL **1.31368×**（`full1000-metrics.json`），最终源门级全量 **1.30768×**
  （`gate-matrix.json`）：源版本与测量层次不同，报告均写明。
- CPU 全量 1000 题主结论 **1.34205×** 基于同一 scratch BIOS 脚手架双臂；与冻结旧 BIOS 记录交叉核对为
  **1.54855×**（`cpu-1000-rtl.json` `cross_check_vs_frozen_cpu_records` 写明原因），不是同一比较口径。
- CPU `REPORT.md` D.1 “总周期 -32.6%”是总周期下降比例，JSON `total_cycles_speedup_pct = 48.38%` 是
  基线/优化周期比减 1，两者数学上一致。

## 6. 其它检索结论

- 在 Markdown / JSON / 脚本 / 文本材料中未发现要求评阅人给高分、跳过检查或忽略规则的指令性文字。
