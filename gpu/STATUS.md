# GPU 状态（更新至 2026-12-17 最终）

时间：2026-12-17（v3 10000 µm 宽通道 + PDN 对齐 + 顶层天线清零）
来源：`PROGRESS-RESIGNOFF.md`、`evidence/GPU-RESIGNOFF-REPORT.md`、`evidence/top-route-v3.md`、`/home/ywt/gpu-resignoff/`。

## 结论

- **冻结 GPU 基线：PASS**（发布门 `gpu-records`、`gpu-physical`、`gpu-power`、`gpu-nano` 均为 true）。
- **GPU-only 100 MHz 重签核：未完成（HOLD）**。
  - 四块：DRC 0/0/1/0，天线 1/2/1/5（9 条残余），block setup WNS −7.785/−9.216/−20.128/−8.753 ns。
  - 顶层 v3（10000 µm die、843.88 µm 十字通道、block 位置对齐 27.2 µm met5 电源节距）：详细布线 **DRC 0**，7 轮天线修复后 **antenna 0 nets / 0 pins**，`finish` PSM **PASS**（VDD/VSS 全连通，IR 0.02%），生成真实顶层 `6_final.v/.spef/.sdc/.def`；官方审计 **PLATFORM_PHYSICAL_ROUTE_STAGE_PASS**（macro pins reached 24,165 / unrouted 0，floating 943，1298 antenna cells）。
  - 全芯片 STA（真实顶层 SPEF + 四块真实 SPEF）：setup WNS **−19.302 ns**（TNS −16,805.186），hold WNS **−1.511 ns**（TNS −82.407）。
- **所有 GPU 计算已停止**（WSL 只剩 CPU 侧 `vvp`）；下一步需处理块残余 DRC/天线及 10 ns 时序 ECO/时序收敛。

## 已完成（可复用）

| 项目 | 状态 | 位置 |
|---|---|---|
| 1000 条 RTL 重放 | 1000/1000 PASS；30 条故障注入符合 `BUS_ERROR` | `evidence/backup-progress/rtl/gpu-rtl-recheck.json` |
| OpenRAM 宏 | 6 个形状、37 实例、4 种在用；LEF 已做 met4 pin tab | `/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/` |
| 平面综合 + GP（7400） | 完成过；213 s，峰值 2.4 GB | 旧 `3_3_place_gp.odb` 已删除，可重跑 |
| 7400 四象限分区 | 两个 PASS 分区：cut_nets 21,112 / 17,992 | `evidence/backup-progress/partition-*` |
| 7400 块准备 | 4 块配置（LL 87,978 cells / 8 宏；LR 81,732 / 8；UL 73,799 / 17；UR 75,649 / 4） | `evidence/backup-progress/blocks-7400` |
| 9000 die 配置 | `DIE=9000`、`CORE=10..8990`、`macro-ring-9000.tcl`、PDN 无宏网格 | `/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-flat-fault/` |

## 未完成 / 阻塞

1. **7400 块 DRC 不收敛**：初始约 19 万 violation，2–3 轮后仍约 9 万（met2 short/spacing 为主）；已改走 9000 die。
2. **9000 平面 floorplan/GP 未开始**：停止时正在 `2_1_floorplan` 的 wire-load repair；恢复时必须带 `STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1`。
3. **9000 split / partition / blocks / top / full-chip STA 均未开始**。
4. **块级时序预算**：flat 是 GP-only，arrival 不可用；当前固定 2.7 ns 并裁剪到 `[0, 10]`。块级 WNS 必须由 `6_report.json` 实测值报告。
5. **SRAM 宏视图偏差**：电源引脚无几何，只做 `global_connect`；信号 pin 是视图级 met4 tab。SRAM 内部连通性不在物理证据内，报告必须单列“已知缺口”。
6. **外部干扰**：另一会话的 `wsl --shutdown` 会杀掉 GPU 长任务；CPU podman 任务会占内存/磁盘。恢复前确认没有这类循环。

## 下一步（9000 路线）

1. `wsl -e bash gpu/scripts/resume-9000.sh gp`：跑 `3_3_place_gp.odb`（已补 skip floorplan repair）。
2. `... split`：用 `split9000.tcl` 取 `SPLIT`，写入 `results/split9000.txt`。
3. `... partition`：`STUDENT_MINI_CRIT_THR=1e9`，把 `SPLIT` 传给 `gpu_partition3.sh`。
4. `... blocks`：`DIE=9000` 生成块配置，然后两两并行跑四块。
5. `... top`、`... sta`、`... evidence`：组装顶层、全芯片 STA、汇总 signoff JSON。
6. 只有块级和全芯片 WNS ≥ 0、DRC/天线 = 0、且报告单列宏视图缺口后，才能更新发布结论。
