# 工作区资产映射

本文件记录重构后每个资产的**规范位置**与**工作副本**，避免 CPU/GPU 互相覆盖。

## 顶层

| 路径 | 大小/文件数（重构时） | 规范来源 | 说明 |
|---|---:|---|---|
| `release/` | 641 MB / 3,378 | `MANIFEST.sha256`、`evidence-index.json` 的冻结对象 | 只读；`verify_release.py` 仍以 `release/` 为根 |
| `cpu/` | 193 MB / 2,842 | CPU 冻结资产 + CPU 优化 + CPU 工具 | 独立 CPU 工作区 |
| `gpu/` | 497 MB / 1,596 | GPU 冻结资产 + GPU 重签核工具 + 恢复快照 | 独立 GPU 工作区 |
| `shared/` | 84 KB / 68 | 共享工具链/主机脚本 | 不包含芯片证据 |

（大小含 `cpu/sources`、`gpu/sources` 两个 20 MB 工作镜像；这两个镜像和 `assets/physical|power` 默认不纳入 git，见 `.gitignore`。）

## CPU

| 资产 | 路径 | 说明 |
|---|---|---|
| 冻结物理 | `cpu/assets/physical/{top,rom-bank-00..24}` | 108 MB / 336 文件；从 `release/physical/cpu` 复制 |
| 冻结功耗 | `cpu/assets/power/{p1,p2,p3}-seed01..10`、`replay/`、顶层记录 | 60 MB / 1,633 文件；从 `release/power/cpu` 复制 |
| 数据 | `cpu/assets/data/` | CPU 记录/数组/golden/摘要/资源；`nano/sessions.json` 仅 cpu 键；`candidates.json` 仅 cpu 条目 |
| 源码镜像 | `cpu/sources/` | `release/sources` 的独立副本；脚本工作根 |
| P3 优化 + A2 | `cpu/optimizations/p3-cpu-fast-numeric/` | 1.6 MB / 84 文件；A2 快照在 `physical-cpu/a2/` |
| 工具 | `cpu/tools/` | A2 OpenRAM 配置、CPU 停机脚本 |
| 入口 | `cpu/scripts/` | status/enter/start-a2/stop |

## GPU

| 资产 | 路径 | 说明 |
|---|---|---|
| 冻结物理 | `gpu/assets/physical/{top,vortex_physical_top_q0..q3,fullchip-sta,partition}` | 322 MB / 225 文件；从 `release/physical/gpu` 复制 |
| 冻结功耗 | `gpu/assets/power/{p1,p2,p3}-seed01..10` + 每 seed 的 `q0..q3` | 117 MB / 378 文件；从 `release/power/gpu` 复制 |
| 数据 | `gpu/assets/data/` | GPU 记录/数组/golden/摘要/资源；`nano/sessions.json` 仅 gpu 键；`candidates.json` 仅 gpu 条目 |
| 源码镜像 | `gpu/sources/` | `release/sources` 副本；补入主机重建的 `gpu_constraint.sdc`、`gpu_pdn_no_macro.tcl`、`pre_global_route_calibrated.tcl` |
| 恢复快照 | `gpu/evidence/backup-progress/` | 35 MB / 44 文件；RTL recheck、两个 7400 分区、4 块配置、宏环 |
| 工具 | `gpu/tools/` | 185 个 GPU 流程/OpenRAM/检查脚本；路径已重写到新位置 |
| 配置 | `gpu/config/gpu_constraint.sdc` | 主机重建的 SDC |
| 入口 | `gpu/scripts/` | status/enter/resume-9000/stop |

## WSL 工作根（不在仓库内）

| 路径 | 归属 | 用途 |
|---|---|---|
| `/home/ywt/cpu-resignoff/a2/` | CPU | A2 工作根（top/cfg/work/status.log） |
| `/home/ywt/cpu-resignoff/orfs-flow/flow/` | CPU | CPU 侧 ORFS flow 副本 |
| `/home/ywt/cpu-resignoff/mini/` | CPU | 原始 CPU 工作树：`a2/`、`chat-work/`、`fast-numeric-test/`、`gate-work/`、`.venv` |
| `/home/ywt/cpu-resignoff/mini/a2/` | CPU | A2 原始输入、早期 OpenRAM/仿真结果 |
| `/home/ywt/gpu-resignoff/` | GPU | GPU 工作根（sources/results/logs/openram） |
| `/home/ywt/src/orfs-clean-aabf2a/flow/` | GPU | GPU ORFS + OpenROAD build |
| `/home/ywt/src/vortex/` | 共享 | Vortex 源码 |
| `/home/ywt/src/OpenRAM-1.2.50/` | 共享 | OpenRAM 源码 |
| `/home/ywt/pdk/share/pdk` | 共享 | sky130A PDK |

`/home/ywt/gpu-resignoff/package` 软链已从旧仓库根改为 `release/`，因此 GPU 脚本里的 `package/data/records/gpu.jsonl` 等路径仍有效。

## 脚本归属规则

- `gpu/tools/`：GPU 平面/分区/块/顶层/STA/证据、OpenRAM 宏、OpenROAD/ORFS GPU 补丁、渲染/检查。
- `cpu/tools/`：CPU A2 OpenRAM 配置、CPU 停机。
- `shared/tools/`：PDK/ORFS/OpenROAD/Vortex 环境构建、通用主机检查、跨芯片紧急停止。
- `cpu/scripts/`、`gpu/scripts/`：面向人的入口，不包含流程实现。

## 不可变基线

`release/` 是发布校验的唯一规范副本。它包含：

- `data/`（两个平台的完整记录/数组/golden/摘要/资源/Nano）
- `physical/`（CPU 25 个 ROM bank + top；GPU top + 4 块 + fullchip-sta + partition）
- `power/`（两个平台逐 seed 功耗）
- `sources/`（冻结源码/脚本/第三方补丁/构建证据）
- `MANIFEST.sha256`、`evidence-index.json`、`release.json`、`report.html`、`verify_release.py`

任何新结果先写入 `cpu/work/` 或 `gpu/work/`；只有经过对应芯片的汇总/评审后，才考虑提升为新的证据目录或新的发布包。
