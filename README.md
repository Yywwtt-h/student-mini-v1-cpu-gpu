# student-mini-v1 CPU + GPU 双芯片并行工作区

本工作区把原来的单一交付目录拆成 **冻结发布包 + 两个互不干扰的芯片工作区 + 共享工具区**：

| 目录 | 角色 | 是否可改 |
|---|---|---|
| `release/` | 冻结的 `student-mini-v1-cpu-gpu` 发布包，`MANIFEST.sha256` / `evidence-index.json` 的路径语义保持不变 | **只读**；改动会使发布校验失效 |
| `cpu/` | CPU（VexRiscv RV32IM）基线证据、P3 优化、A2 独立物理实现的独立工作区 | 是 |
| `gpu/` | GPU（Vortex 1c2w4t）基线证据、GPU-only 重签核脚本与恢复快照的独立工作区 | 是 |
| `shared/` | PDK/ORFS/OpenROAD/Yosys/Verilator 等共享工具链脚本，以及双芯片资源协调规则 | 是 |

## 当前执行状态（2026-12-09 18:30 +08:00）

- **所有 EDA/仿真计算任务已停止**：WSL 内没有 OpenROAD、ORFS、Yosys、Verilator 或 podman 计算进程；内存约 12 GiB 空闲。
- **发布包完整性**：`release/` 通过 `verify_release.py`，`problems = []`；发布状态仍是 `PARTIAL_NOT_RELEASED`，唯一未通过的门是 `one-hour`（如实保留，未改写）。
- **CPU**：冻结基线的 1000 条记录、物理实现（top + 25 个 ROM bank）和逐 seed 功耗均已完成；P3 快速数值优化完成；A2 独立平坦物理实现停在全局布线拥塞，门级启动仍未打通。详见 `cpu/STATUS.md`。
- **GPU**：1000/1000 RTL 重放通过；OpenRAM 宏、分区和 7400 块流程已做过但 DRC 不收敛；9000 die 的配置已就绪，但平面 floorplan/GP、分区、四块、顶层和全芯片 STA 尚未开始。详见 `gpu/STATUS.md`。
- **外部风险**：另一个会话如果执行 `wsl --shutdown`，会同时杀掉两个芯片的任务；目录隔离无法隔离 WSL 内核。恢复长任务前请确认没有这种循环。

## 隔离规则

1. **只在自己的目录里写文件**：
   - CPU：Windows `cpu/`；WSL `/home/ywt/cpu-resignoff/a2`、`/home/ywt/cpu-resignoff/orfs-flow/flow`。
   - GPU：Windows `gpu/`；WSL `/home/ywt/gpu-resignoff`、`/home/ywt/src/orfs-clean-aabf2a/flow`。
2. **不要修改 `release/`**。需要新的物理/功耗/数据结果时，写到 `cpu/work/`、`gpu/work/` 或各自的 `assets/` 工作副本，再由对应芯片的汇总脚本生成证据。
3. **停任务用芯片自己的脚本**：
   - CPU：`wsl -e bash cpu/scripts/stop.sh`
   - GPU：`wsl -e bash gpu/scripts/stop.sh`
   - `shared/tools/stop_all.sh` 会同时停两个芯片，只在确认两边都要停时使用。
4. **并行时先看内存**：两个重任务同时跑时，单边默认 2 vCPU；建议合计不超过约 10–11 GiB。启动脚本会调用 `shared/tools/chip-guard.sh` 检查另一侧是否在跑、剩余内存是否足够。
5. **WSL 生命周期是共享故障域**：不要在任一侧有任务时执行 `wsl --shutdown`；需要重启时先确认两边都空闲。

## 快速开始

在仓库根目录执行（Windows 下用 WSL）：

```bash
# 校验冻结发布包（约 2 分钟）
wsl -e bash verify-release.sh

# 看 CPU 当前进程/结果/日志
wsl -e bash cpu/scripts/status.sh

# 看 GPU 当前进程/结果/日志
wsl -e bash gpu/scripts/status.sh

# 进入各自的工作根
wsl -e bash cpu/scripts/enter-wsl.sh
wsl -e bash gpu/scripts/enter-wsl.sh
```

## 资产口径

- `release/` 内的 `data/`、`physical/`、`power/`、`sources/` 是**冻结原件**，也是 `MANIFEST.sha256` / `evidence-index.json` 的校验对象。
- `cpu/assets/`、`gpu/assets/` 是**按芯片切分的工作副本**：数据已按平台过滤，物理/功耗证据按实现复制；`cpu/sources`、`gpu/sources` 是 `release/sources` 的独立工作镜像（默认不纳入 git，见 `.gitignore`）。
- `gpu/evidence/backup-progress/` 是 2026-12-09 18:20 的 GPU 恢复最小集合（43 个文件 + 清单）。
- `cpu/optimizations/p3-cpu-fast-numeric/` 是 CPU P3 优化和 A2 物理快照，已从根目录迁入。

详细目录映射见 `WORKSPACE-MAP.md`。
