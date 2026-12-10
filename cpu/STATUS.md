# CPU 状态（重构后快照）

时间：2026-12-09 18:30 +08:00（目录重构完成时）
来源：`optimizations/p3-cpu-fast-numeric/physical-cpu/a2/PROGRESS.md`、`a2/STATUS.md`、`release/release.json`。

## 结论

- **冻结 CPU 基线：PASS**（发布门 `cpu-records`、`cpu-physical`、`cpu-power`、`cpu-nano` 均为 true）。
- **A2 独立平坦物理实现：未完成、未签核**。当前停在全局布线拥塞；不能把它当作新的物理 PASS。
- **所有 CPU 计算已停止**；`/home/ywt/cpu-resignoff/a2` 的 guard 状态最后一次是 `gpu_active`（18:14），没有 CPU 进程。

## 已完成（可复用）

| 项目 | 状态 | 位置 |
|---|---|---|
| 冻结 CPU 1000 条记录 | PASS | `assets/data/records/cpu.jsonl` |
| 冻结 CPU 物理 top + 25 ROM bank | PASS，WNS +0.0648 / hold +0.325 / DRC 0 / antenna 0 | `assets/physical/` |
| 冻结 CPU 逐 seed 功耗 | PASS | `assets/power/` |
| CPU NanoChat 12 题 | 12/12 token 一致 | `assets/data/nano/sessions.json` |
| P3 fast-numeric 优化 | P3 −45.71%，Q&A −18.23%，token 不变 | `optimizations/p3-cpu-fast-numeric/results/` |
| A2 新边界/存储/ROM 宏/floorplan/PDN/place/CTS | 完成 | `optimizations/p3-cpu-fast-numeric/physical-cpu/a2/` + `/home/ywt/cpu-resignoff/a2/` |

## 未完成 / 阻塞

1. **A2 全局布线**：最好 overflow 5,671，9.9% utilization；继续跑 overflow-removal 批次不能收敛。候选方案：扩大 die、routability-driven placement、或生成与轨道对齐的 32x1024 SRAM 宏。
2. **A2 detailed route / SPEF / SDF / post-route STA**：未达到。
3. **A2 门级交互**：Icarus SDF 吞吐约 30–50 cycles/s；交付物理 top 的固定 ROM 与交互固件不是同一构建，启动路径未打通。A1（基线物理 top）门级 11-token Q&A 也未完成。
4. **资源/干扰**：历史上 GPU 控制器按旧 CPU 路径 `cpu-a2`/`cpu-flow`/`mini/a2` 杀进程；CPU 工作根已迁到 `/home/ywt/cpu-resignoff/`，旧模式不再匹配。GPU 停机脚本已隔离，但 `shared/tools/stop_all.sh` 仍会同时停两边。

## 下一步

1. 在 `cpu/work/` 或 `/home/ywt/cpu-resignoff/a2` 里做 GRT 拥塞实验；不要覆盖 `assets/physical`。
2. 先解决 GRT，再跑 route/finish/abstract 和 OpenSTA；结果写回 `optimizations/.../a2/results/` 或 `cpu/work/`。
3. 门级启动单独推进：确认 ROM 内容/SDRAM 启动/串口路径；在拿到完整 11-token 转录前不要声明门级 PASS。
4. 启动长任务用 `cpu/scripts/start-a2.sh`；与 GPU 并行时保持合计内存 ≤ 约 11 GiB，并避免 `wsl --shutdown`。

## Update 2026-12-10 (host A2 rerun)

- All 13 ROM bank macros were rebuilt on the host ORFS flow; the top
  synth -> floorplan -> place -> CTS completed and **post-CTS timing is now
  clean**: setup WNS +0.0732 ns (legalized cells), hold WNS +0.0067 ns (independent OpenSTA,
  `optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/host-sta-post-cts.log`).
- Changes that closed it: clock pin on the top edge at x~2800
  (`config/pins_sysclk_center.tcl`), the `data_mem_quad` macros in the top
  SRAM row, ROM rows moved up to y=1000/1610, CTS repair enabled, and a
  best-snapshot `repair_timing` loop in
  `scripts/host/cpu_close_timing.sh`.
- Global routing / detailed route / SPEF / SDF / post-route STA are still
  pending; GRT has not been re-attempted with this placement.
