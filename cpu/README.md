# CPU 工作区（VexRiscv RV32IM）

本目录只放 CPU 侧资产。GPU 侧在 `../gpu/`，冻结发布包在 `../release/`。

## 目录

| 路径 | 内容 |
|---|---|
| `assets/physical/` | 冻结 CPU 物理实现：`top/` + `rom-bank-00..24/`（DEF/SPEF/网表/SDC/abstract/logs） |
| `assets/power/` | 冻结 CPU 逐 seed 功耗：`p1-seed01..10`、`p2-seed01..10`、`p3-seed01..10`、`replay/`、顶层记录 |
| `assets/data/` | CPU 记录/数组/golden/摘要/资源 guard；`nano/sessions.json` 只保留 cpu 键 |
| `sources/` | `release/sources` 的独立工作镜像；脚本从这里的 `scripts/` 运行 |
| `optimizations/p3-cpu-fast-numeric/` | CPU P3 快速数值优化；`physical-cpu/a2/` 是 A2 平坦物理实现快照 |
| `tools/` | CPU 专用 OpenRAM A2 探测、停机脚本 |
| `scripts/` | 进入 WSL、状态、启动 A2、停止 CPU 的入口 |
| `work/` | 新 CPU 运行/临时结果（git 忽略） |
| `logs/` | CPU 运行日志（git 忽略） |

## 当前状态

### 冻结基线（release/cpu）

- 1000 条记录：P1 330 + P2 340 + P3 330，全部 PASS。
- 物理：CPU top + 25 个 ROM bank；`wns_ns = +0.0648`，`hold_wns_ns = +0.325`，DRC 0，antenna 0。
- 功耗：P1 180.297 mW、P2 180.788 mW、P3 184.026 mW（逐 seed 10 条，100 MHz / 1.8 V / 25 °C）。
- NanoChat：12/12 token 精确一致。

### P3 优化（优化分支）

- P3 cycles −45.71%；Q&A cycles −18.23%；生成 token 与基线完全一致。
- 证据：`optimizations/p3-cpu-fast-numeric/results/`、`interactive/results/`。

### A2 独立平坦实现（进行中，未签核）

- 已完成：新边界、复位/存储投影、13 个 ROM bank 宏、15 个 `sky130_sram_2kbyte_1rw1r_32x512_8`、floorplan/PDN、placement、CTS。
- 阻塞：全局布线未收敛（最好 overflow 5,671，9.9% utilization）；detailed route/SPEF/SDF/post-route STA 未达到。
- 门级：Icarus 可启动到 BIOS banner，但 11-token 交互 Q&A 未完成；交付的物理 top 固定 ROM 与交互固件不是同一构建，启动路径仍未打通。
- 这不是 PASS；详见 `optimizations/p3-cpu-fast-numeric/physical-cpu/a2/STATUS.md` 和 `PROGRESS.md`。

## WSL 工作根

| 路径 | 用途 |
|---|---|
| `/home/ywt/cpu-resignoff/a2/` | A2 工作根：`top/` 输入、`cfg/` 配置、`work/` ORFS 结果、`status.log`、`guard.log` |
| `/home/ywt/cpu-resignoff/orfs-flow/flow/` | CPU 侧 ORFS flow 副本（与 GPU 的 `/home/ywt/src/orfs-clean-aabf2a` 分开） |
| `/home/ywt/cpu-resignoff/mini/` | 原始 CPU 工作树：`a2/`、`chat-work/`、`fast-numeric-test/`、`gate-work/`、`.venv`（shebang 已重写） |
| `/home/ywt/cpu-resignoff/mini/a2/` | A2 原始输入和早期 OpenRAM/仿真结果 |

## 入口

```bash
# 状态（进程、磁盘、内存、最近日志）
wsl -e bash cpu/scripts/status.sh

# 进入 /home/ywt/cpu-resignoff/a2
wsl -e bash cpu/scripts/enter-wsl.sh

# 启动 A2 可恢复的 timing-closure 流程（长任务，默认 nohup）
wsl -e bash cpu/scripts/start-a2.sh

# 只停 CPU（不碰 GPU）
wsl -e bash cpu/scripts/stop.sh
```

`start-a2.sh` 会先调用 `shared/tools/chip-guard.sh cpu`：如果 GPU 正在跑，会打印警告；如果剩余内存低于阈值则拒绝启动。允许并行时设置 `CO_RESIDENT=1`。

## 边界与注意

- 旧 GPU 控制器曾按旧路径 `cpu-a2` / `cpu-flow` / `mini/a2` 杀进程并删除 `mini/a2/orfs`。CPU 工作根已迁到 `/home/ywt/cpu-resignoff/`，旧模式不再匹配；但 `shared/tools/stop_all.sh`、`shared/tools/stop_blocks_cpu.sh` 仍会同时停 CPU 和 GPU，只在确认两边都要停时使用。
- 不要从 CPU 目录修改 `release/` 或 `gpu/`。需要复用冻结输入时，从 `assets/data/golden/` 或 `sources/` 读取。
- 物理/功耗证据是冻结副本；新结果写到 `cpu/work/`，不要覆盖 `assets/physical|power` 里的基线。
