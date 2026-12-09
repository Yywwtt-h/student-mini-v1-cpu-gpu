# GPU 恢复快照

`backup-progress/` 是 2026-12-09 18:20 暂停 GPU-only 重签核时保存的最小恢复集合（43 个文件）：

- `rtl/gpu-rtl-recheck.json`：1000 条 RTL 重放对比；
- `partition-mincut/`、`partition-timing/`：7400 两个 PASS 分区的 `completion.json` / `nets.tsv` / `ports.tsv` / `macros.tsv` / 日志；
- `blocks-7400/`：四个象限块配置、预算、引脚、SDC、顶层网表；
- `macro-ring-7400.tcl`、`macro-ring-9000.tcl`、`macro-insts.txt`、`flat-config.mk`；
- `completion.json`（GPU timing boundary）、`MANIFEST.json`。

`MANIFEST.json` 的 `rel` 已重写为 `gpu/evidence/backup-progress/...`，文件 SHA 未变。

这不是新的物理 PASS；7400 块 DRC 未收敛，9000 方案尚未开始。当前状态见 `gpu/STATUS.md`，完整历史见 `gpu/PROGRESS-RESIGNOFF.md`。
