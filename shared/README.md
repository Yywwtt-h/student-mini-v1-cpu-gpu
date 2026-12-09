# shared：双芯片共享层

这里放**两边都可能用、但不属于某一个芯片**的东西。

## 内容

| 路径 | 内容 |
|---|---|
| `tools/` | 工具链/环境 bootstrap、OpenROAD/ORFS/Vortex 构建、通用主机检查、跨芯片紧急停止 |
| （无二进制） | PDK、编译器、Python 环境、ORFS/OpenROAD 源码都在 WSL 的 `/home/ywt/...`，不复制进仓库 |

## 共享工具链（WSL）

| 组件 | 位置 |
|---|---|
| PDK `sky130A` | `/home/ywt/pdk/share/pdk` |
| OpenROAD（含 DRT batch 补丁） | `/home/ywt/tools/openroad-install/bin/openroad`、`~/.local/bin/openroad` |
| OpenSTA | `~/.local/bin/sta` |
| Yosys 0.69 | `/home/ywt/tools/vortex-tools/yosys/bin/yosys` |
| Verilator 5.050 | `/home/ywt/tools/vortex-tools/verilator/bin/verilator` |
| Vortex | `/home/ywt/src/vortex` |
| OpenRAM 1.2.50 | `/home/ywt/src/OpenRAM-1.2.50` |
| GPU ORFS/OpenROAD 源码 | `/home/ywt/src/orfs-clean-aabf2a` |
| CPU ORFS flow 副本 | `/home/ywt/cpu-resignoff/orfs-flow/flow` |

## 并行规则

- 两个芯片各自最多 2 vCPU；合计内存建议 ≤ 约 10–11 GiB（WSL 总内存约 13 GiB）。
- 启动任一侧长任务前运行 `bash shared/tools/chip-guard.sh cpu` 或 `gpu`：它会检查另一侧进程和剩余内存。
- `shared/tools/stop_all.sh`、`shared/tools/stop_blocks_cpu.sh` 会**同时停两个芯片**，只在确认两边都要停时使用。日常停任务用 `cpu/scripts/stop.sh` 或 `gpu/scripts/stop.sh`。
- `wsl --shutdown` 是共享故障域；不要在任一侧有任务时执行。

## 发布校验

```bash
wsl -e bash verify-release.sh
```

校验对象是 `release/`；`release/verify_release.py` 的 `problems = []` 是目录重构的基线。
