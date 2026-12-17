# GPU 工作区（Vortex 1c2w4t）

本目录只放 GPU 侧资产。CPU 侧在 `../cpu/`，冻结发布包在 `../release/`。

## 目录

| 路径 | 内容 |
|---|---|
| `assets/physical/` | 冻结 GPU 物理实现：`top/`、`vortex_physical_top_q0..q3/`、`fullchip-sta/`、`partition/` |
| `assets/power/` | 冻结 GPU 逐 seed 功耗：`p1/p2/p3-seed01..10`、每个象限 `q0..q3` 的功耗记录 |
| `assets/data/` | GPU 记录/数组/golden/摘要/资源 guard；`nano/sessions.json` 只保留 gpu 键 |
| `sources/` | `release/sources` 的独立工作镜像；GPU 主机重建的 `gpu_constraint.sdc`、`gpu_pdn_no_macro.tcl`、`pre_global_route_calibrated.tcl` 已补入 `integration/student-mini/` |
| `tools/` | GPU 重签核脚本：平面/分区/块/顶层/STA/证据、OpenRAM、OpenROAD 补丁、检查脚本 |
| `config/` | GPU 主机侧 SDC 等配置 |
| `evidence/backup-progress/` | 2026-12-09 18:20 的恢复快照（43 文件，含 RTL recheck、分区、块配置、宏环） |
| `optimizations/p3-gpu-fast-numeric/` | GPU P3 fast-numeric 优化：patch、设计/正确性说明、host 等价测试、RTL 前后对比证据 |
| `scripts/` | 进入 WSL、状态、9000 die 恢复、停止 GPU 的入口 |
| `work/` | 新 GPU 运行/临时结果（git 忽略） |
| `logs/` | GPU 运行日志（git 忽略） |

`PROGRESS-RESIGNOFF.md` 是重构前的完整进度快照，保留原文；本文件与 `STATUS.md` 是重构后的入口说明。

## 当前状态（2026-12-17 更新）

- **功能重放：1000/1000 PASS**（`gpu/evidence/backup-progress/rtl/gpu-rtl-recheck.json`）；30 条总线故障注入按预期返回 `BUS_ERROR`；周期约为冻结值的 0.92×。
- **冻结 GPU 物理/功耗/Nano：发布门已通过**（层次化：top + 4 个象限块，全芯片 STA 签核）。
- **GPU-only 重签核（100 MHz）未完成（HOLD）**：
  - 9000 die 四块：DRC 0/0/1/0，残余天线 1/2/1/5（9 条），block setup WNS −7.785/−9.216/−20.128/−8.753 ns，hold 为正；
  - 顶层 v3：改用 10000 µm die、843.88 µm 十字通道、block 原点按 27.2 µm met5 电源节距对齐；详细布线 18 轮收敛到 **DRC 0**，随后 7 轮天线修复到 **0 nets / 0 pins**，`finish` PSM **PASS**（VDD/VSS 全连通，IR 0.02%），生成真实顶层 `6_final.v/.spef/.sdc/.def`；官方审计 **PLATFORM_PHYSICAL_ROUTE_STAGE_PASS**（macro pins reached 24,165/24,165, unrouted 0，floating 943，1298 antenna cells）；
  - 全芯片 STA（真实顶层 SPEF + 四块真实 SPEF）：setup WNS −19.302 ns（TNS −16,805.186），hold WNS −1.511 ns（TNS −82.407）；
  - 证据与尝试记录：`gpu/evidence/GPU-RESIGNOFF-REPORT.md`、`gpu/evidence/top-route-v3.md`、`top-route-v3.json`、`fullchip-sta-v3/`、`top-route-attempts.md`、`top-route-attempts.json`、`top-route-fixes/`。
- **所有 GPU 计算已停止**；CPU 侧 `vvp` 未受影响。
- **GPU P3 优化（软件/kernel 路径，不改硬件网表）**：见 `optimizations/p3-gpu-fast-numeric/`；对 mapped-core RTL 的 330 条 P3 记录（10 seed × 33 case）做逐位正确性与周期对比。

## WSL 工作根

| 路径 | 用途 |
|---|---|
| `/home/ywt/gpu-resignoff/` | GPU 工作根：`sources/`、`results/`、`logs/`、`openram/`；`package` 软链已指向 `release/` |
| `/home/ywt/src/orfs-clean-aabf2a/flow/` | GPU 侧 ORFS + 打过 DRT batch 补丁的 OpenROAD 源码/build |
| `/home/ywt/tools/` | OpenROAD/OpenSTA/Yosys/Verilator/LLVM 等工具 |
| `/home/ywt/src/vortex/`、`/home/ywt/src/OpenRAM-1.2.50/` | Vortex 与 OpenRAM 源码 |

## 入口

```bash
# 状态（进程、磁盘、内存、平面/分区/块/结果）
wsl -e bash gpu/scripts/status.sh

# 进入 /home/ywt/gpu-resignoff
wsl -e bash gpu/scripts/enter-wsl.sh

# 9000 die 恢复：先看计划，再逐阶段执行
wsl -e bash gpu/scripts/resume-9000.sh plan
wsl -e bash gpu/scripts/resume-9000.sh gp
wsl -e bash gpu/scripts/resume-9000.sh split
wsl -e bash gpu/scripts/resume-9000.sh partition
wsl -e bash gpu/scripts/resume-9000.sh blocks
wsl -e bash gpu/scripts/resume-9000.sh top
wsl -e bash gpu/scripts/resume-9000.sh sta
wsl -e bash gpu/scripts/resume-9000.sh evidence

# 只停 GPU（不碰 CPU）
wsl -e bash gpu/scripts/stop.sh
```

## 关键约束

- 9000 的平面流程必须带 `STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1`（`gpu_flat_gp.sh` 已补上），否则约 5 万个 endpoint 的 wire-load repair 会跑很久。
- 块级时序预算目前用固定 2.7 ns 并在 `[0, 10]` 裁剪；块级 WNS 必须由块 `6_report.json` 实测值报告，不能声称达标。
- SRAM 宏的信号 pin 是 `promote_macro_pins.py` 做的 met4 边界 tab（视图级提升），电源引脚无几何、只做 `global_connect`；SRAM 内部电源/信号连通性不在本次物理证据内。
- 不要修改 `release/`；新的 9000 结果写到 `/home/ywt/gpu-resignoff/sources/build/...`，汇总到 `gpu/work/` 或 `gpu/evidence/`。
- 与 CPU 并行时先看内存；两个重任务合计建议 ≤ 约 11 GiB。不要在 GPU 长任务期间执行 `wsl --shutdown`。
