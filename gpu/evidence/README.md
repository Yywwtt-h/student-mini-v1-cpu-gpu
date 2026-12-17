# GPU 恢复快照

`backup-progress/` 是 2026-12-09 18:20 暂停 GPU-only 重签核时保存的最小恢复集合（43 个文件）：

- `rtl/gpu-rtl-recheck.json`：1000 条 RTL 重放对比；
- `partition-mincut/`、`partition-timing/`：7400 两个 PASS 分区的 `completion.json` / `nets.tsv` / `ports.tsv` / `macros.tsv` / 日志；
- `blocks-7400/`：四个象限块配置、预算、引脚、SDC、顶层网表；
- `macro-ring-7400.tcl`、`macro-ring-9000.tcl`、`macro-insts.txt`、`flat-config.mk`；
- `completion.json`（GPU timing boundary）、`MANIFEST.json`。

`MANIFEST.json` 的 `rel` 已重写为 `gpu/evidence/backup-progress/...`，文件 SHA 未变。

这不是新的物理 PASS；7400 块 DRC 未收敛。9000 四块已完成但仍有 DRC/天线残余；顶层 v3（10000 µm 宽通道 + PDN 对齐）已 DRC 0、天线 0、PSM PASS 并产出真实顶层 SPEF，但 10 ns 时序未闭合（setup −19.302 ns / hold −1.511 ns）且块残余仍在。最新状态见 `top-route-v3.md`、`GPU-RESIGNOFF-REPORT.md`、`gpu/STATUS.md`，完整历史见 `gpu/PROGRESS-RESIGNOFF.md`。

## 2026-12-18 评分补证

- `GPU-FINAL-REPORT.md`：综合报告（条件表、B1 手算对照、B4.1 图、Nano 回答原因、A4.2/A4.3 证据索引）。
- `handcalc/`：逻辑努力 vs STA、Elmore vs SPEF、αCV²f vs 功耗报告的 JSON/CSV、复现脚本说明和 conditions.json。
- `figures/`：5 张单论点 SVG 图。
- `raw/`：STA/top route/Nano transcript/gate replay 原始日志压缩副本与 `SHA256SUMS`。
