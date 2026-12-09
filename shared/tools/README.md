# shared/tools

| 文件组 | 用途 |
|---|---|
| `build_openroad*.sh`、`apply_drt_patch.sh` | 构建带 DRT batch 补丁的 OpenROAD/OpenSTA；GPU 和 CPU 共用 |
| `build_orfs.sh`、`bootstrap_orfs.sh`、`setup_orfs*.sh`、`orfs_deps.sh` | ORFS 依赖与构建 |
| `clone_*.sh`、`fetch_all.sh`、`deps_vortex.sh`、`vortex_submodules.sh`、`build_vortex.sh` | Vortex/OpenRAM 源码获取与构建 |
| `build_pdk*.sh`、`check_pdk.sh`、`wait_pdk.sh` | PDK 安装/检查 |
| `free_space.sh`、`mem_now.sh`、`top_mem.sh`、`vm_state.sh`、`watch_vm.sh` | 主机资源观察 |
| `chip-guard.sh` | 启动前检查另一芯片是否在跑、剩余内存是否足够 |
| `stop_all.sh`、`stop_blocks_cpu.sh` | 同时停两个芯片的紧急脚本；日常用各芯片的 `stop.sh` |
| `show_keys.py`、`status.sh`、`test_link.sh`、`test_print_vars.sh`、`launch.sh` | 通用检查/入口 |

脚本中的 WSL 路径按当前工作区写死；移动仓库后需要整体替换 `/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu`。
