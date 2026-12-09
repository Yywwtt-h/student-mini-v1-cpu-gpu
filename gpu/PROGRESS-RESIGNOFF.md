# GPU-only 重签核工作进度快照（用户要求暂停并保存）

> **2026-12-09 18:30 目录重构完成后的说明**
>
> 本文件保留 18:20 的原始快照，未改写历史结论。新的工作入口在 `gpu/README.md`、`gpu/STATUS.md`；
> 恢复脚本为 `gpu/scripts/resume-9000.sh`，停机用 `gpu/scripts/stop.sh`。GPU 工具已从仓库根移入
> `gpu/tools/`，脚本内的 Windows 路径已重写；WSL GPU 工作根 `/home/ywt/gpu-resignoff` 未移动。
> CPU 工作根已另迁到 `/home/ywt/cpu-resignoff/{a2,mini,orfs-flow}`，因此下文历史记录中的
> `/home/ywt/mini/a2`、`~/cpu-a2`、`~/cpu-flow` 是重构前路径。
> 冻结发布包现在位于 `release/`，`/home/ywt/gpu-resignoff/package` 软链已指向它。

- 时间：2026-12-09 18:20 (+08:00)
- 状态：**全部计算任务已停止**（OpenROAD/ORFS/Yosys/podman 均无残留进程），等待目录结构重排。
- 工作区：`C:\Users\19201\Desktop\student-mini-v1-cpu-gpu`
- 运行环境：WSL2 Ubuntu（默认用户 `ywt`），WSL VHD 已从 C: 迁到 `D:\WSL\Ubuntu`（C: 可用 84 GB，根文件系统 910 GB 可用）。
- 本文件 + `backup-progress/`（35 MB，43 个文件）+ `progress-resignoff.json` 是恢复所需的最小集合。

---

## 1. 目标与验收口径

GPU-only 重签核（不做优化、不做 CPU 工作，CPU 产物只作冻结背景引用）：

- 按 100 MHz（10 ns）从 RTL 重建 `student-mini-v1-cpu-gpu` 的 GPU 物理实现；
- **块级 WNS ≥ 0**；
- **天线 / DRC = 0**；
- 功能与冻结 golden 逐题一致（1000 条记录）。

---

## 2. 环境（已重建并验证）

| 组件 | 版本 / 提交 | 路径 |
|---|---|---|
| ORFS | `aabf2a39` | `/home/ywt/src/orfs-clean-aabf2a/flow` |
| OpenROAD | `90e29809c3d41f5ad289576e4c0c05b80c700bcd`（含 STUDENT_MINI_DRT_BATCH_SIZE 补丁、LTO 关闭） | `/home/ywt/tools/openroad-install/bin/openroad`；`~/.local/bin/openroad`、`openroad-drtbatch` |
| OpenSTA | 3.1.0 | `~/.local/bin/sta` |
| Yosys | 0.69 | `/home/ywt/tools/vortex-tools/yosys/bin/yosys` |
| Verilator | 5.050 | `/home/ywt/tools/vortex-tools/verilator/bin/verilator` |
| Vortex | `b8c5a24`（子模块 ramulator/softfloat 已手工构建） | `/home/ywt/src/vortex` |
| OpenRAM | 1.2.50（`/home/ywt/src/OpenRAM-1.2.50`） | 宏输出 `sources/build/openram/vortex-banked/` |
| PDK | sky130A | `PDK_ROOT=/home/ywt/pdk/share/pdk` |

关键已做的环境修补：

- OpenROAD 链接：统一使用 or-tools 自带的 Abseil 2025（`-Dabsl_DIR=.../or-tools/lib/cmake/absl`，并 `-I or-tools/include`），LTO 关闭、`-j2`；
- `libjemalloc2` 已安装（DRT/天线轮次用）；
- WSL 曾因 **宿主机 C: 盘满（0 字节可用）** 出现 ext4 I/O error（`/bin/bash` 都读不出）；通过清理回收站 + 清理 `~/.local/share/opencode/shell` 缓存释放约 14.6 GB，随后 `wsl --manage Ubuntu --move D:\WSL\Ubuntu`，现 C: 84 GB 可用、WSL 根 910 GB 可用。**不是文件系统损坏，是宿主机磁盘满**。

外部干扰（重要）：

- 另一个 opencode 会话（Windows Terminal TUI）会周期性执行 `wsl --shutdown`（约每 2.5 分钟）并重复拉起 CPU/podman 任务（`/home/ywt/mini/a2`、`~/cpu-a2`、`~/cpu-flow`、`~/src/orfs-cpu`）。这些会杀掉 GPU 长任务、占满内存/磁盘。用户已确认停止该会话；我已多次 kill 其 TUI 客户端与 podman 容器，但它可能被服务端继续拉起。**恢复工作前请确认没有新的 `wsl --shutdown` 循环和 CPU podman 任务。**

---

## 3. 已完成（可复用的硬结果）

### 3.1 功能：1000/1000 通过（门级映射网表 + 物理边界适配器）

- 运行：`sources/scripts/run_student_mini_gpu_platform_rtl.py`（Verilator 5.050，10 ns）
- 构建工作目录（PASS）：`/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/e27a1d10c1419412bd4f7fc7907821a90148e81f976d580ef1fb7b9f8968ef73`
  - 状态：`GPU_PLATFORM_RTL_BUILD_STAGE_PASS`；3000 个 `record.json`（1000 题 × class 0/4/7）
- 判定器：`validate_recheck.py`（对比 `package/data/records/gpu.jsonl` 的 1000 条冻结 golden）
- 结果：`/home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json`（已备份到 `backup-progress/rtl/`）
  - total 1000 / passed 1000 / failed 0
  - 状态、输出位、selected、dcache/memory 计数全部一致
  - 30 条总线注入故障已由 `prepare_student_mini_gpu_fault.py` 正确注入（`device_fault=1` → `BUS_ERROR`）
  - 周期相对冻结约 0.92×（中位 0.916，范围 0.910–0.935），属重建工具链/代码生成差异

### 3.2 OpenRAM SRAM 宏（6 个物理形状，37 实例 / 4 种在用）

- 目录：`/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/`
  - `vortex_sp_32x256_w1`（16 实例，651.07×381.61）
  - `vortex_sp_64x128_w8`（16 实例，703.79×368.24）
  - `vortex_sp_32x1024_w4`（4 实例，1068.27×656.95）
  - `vortex_dp_80x64_w4`（1 实例，817.35×242.83）
  - 另有 `vortex_sp_32x512_w4`、`vortex_sp_128x128_w16`（已生成、当前布局未用）
- 生成配方（1.2.50，a2-verified）：`local_array_size=16`、`route_supplies=False`、`perimeter_pins=False`、`check_lvsdrc=False`、`num_rw_ports=0`、`num_r_ports=1`、`num_w_ports=1`、`write_size=word_size`
- SRAM 绑定 PASS：`sources/build/student-mini/gpu-macro-boundary/f684124d.../project-banked.v`（37 实例）
- 时序/故障边界：`sources/build/student-mini/gpu-timing-boundary/ae31e53c.../boundary/`（FMA 拆分、pending-read 寄存器、故障适配器；`formal_baseline=False`，以 1000 条仿真为证据）
- **视图修补（重要偏差，已记录）**：OpenRAM 1.2.50 在此配方下
  - 电源引脚 `vccd1/vssd1` 为空 abutment（无几何）；`route_supplies=True/"ring"` 在 `connect_vbus` 处不收敛，无法重生成；
  - 信号引脚是 macro 内部 met3 小矩形，被自身 met1/met2/met3/met4 OBS 包围，DRT 报 `DRT-0073 No access point`；
  - 修补：`promote_macro_pins.py` 给每个信号引脚在 macro 顶部/底部边界条加 met4 tab（共 890 个引脚），LEF 带 `PIN_TAB_PROMOTED` 标记；这是**视图级提升**，SRAM 内部连接/电源几何不属于本次物理证据。

### 3.3 平面实现（7400 die，已完成到分区/块准备）

- 平面综合：`gpu-flat-fault`（`1_2_yosys.v` 191 MB，`1_synth.odb` 239 MB），316,800 实例（316,763 标准单元 + 37 宏），标准单元面积 4.82 mm²，宏 11.13 mm²。
- 平面 GP（7400，`GPL_TIMING_DRIVEN=0`、`GPL_ROUTABILITY_DRIVEN=0`、引脚只在左右边缘）：已完成（213 s，峰值 2.4 GB），输出过 `3_3_place_gp.odb`（在重排前已删除，可重跑）。
- 四象限切割（两个 PASS 分区，均保留在 `sources/build/student-mini/gpu-quadrant-partition/`，并已备份小文件）：
  - `5a5003c0...`：时序阈值 2.5；cut_nets **21,112**；split `3962 3400 3799 3400`；quad.v 180.7 MB
  - `d0e2b28b...`：**min-cut 阈值 1e9**（对所有跨区网做割最小化）；cut_nets **17,992**；split 同上；quad.v 176.9 MB
- 块准备（7400）成功：`sources/build/student-mini/gpu-blocks-v1/`（summary + 4 个块配置，已备份）
  - LL 87,978 cells / 8 宏；LR 81,732 / 8；UL 73,799 / 17；UR 75,649 / 4
  - 为容纳边界引脚做了：pinwheel split（按 cell 中位线）、水平/垂直边容量重平衡（`slot_count` 考虑宏 keepout）、`--keepout-reach 120`
- PDN 工作区修补：`integration/student-mini/gpu_pdn_no_macro.tcl`（去掉宏网格，只保留标准单元 met1/met4/met5 + 块 met5 电源引脚；宏电源只做 `global_connect`）。
- 块 P&R 尝试（7400，LL+LR 并行）：
  - 修好 DRT 引脚访问后，GRT/DRT 能进入；
  - 但 **DRT 无法收敛**：初始 ~19 万 violation，2–3 轮后仍 9 万（以 met2 Short/Metal Spacing 为主），继续跑没有 DRC=0 的希望；
  - 期间还发现块预算不可用（flat GP-only 的 arrival 可达数十 ns，`set_input_delay` 出现 -73 ns，repair 死循环），已加 `--fixed-budget 2.7` 与 `[0, period]` 裁剪；
  - 这些 7400 块结果已删除，避免与新目录结构混淆。

### 3.4 9000 die 重新尝试（**已改配置，未完成**）

判断：7400 的块在 3.63×3.63 mm 内 8 万 cell + 7.5k 边界引脚/边，拥塞导致 DRC 无法收敛；将 die 放大到 9000（块 4.43×4.43 mm，面积 +47%，边界容量 vert 6.3k / horz 9.3k）是当前最有希望同时满足 DRC=0 与块级 WNS≥0 的路径。

已完成的改动：

- `gen_ring_placement.py`：`DIE=9000`，生成 `macro-ring-9000.tcl`（q0/q1/q2/q3 宏数 8/8/17/4，已检查全在各自 block box 内）
- 平面配置 `sources/build/student-mini/gpu-flat-fault/config.mk`：
  - `DIE_AREA = 0 0 9000 9000`，`CORE_AREA = 10 10 8990 8990`
  - `MACRO_PLACEMENT_TCL = .../macro-ring-9000.tcl`
  - 已含：`PLACE_PINS_ARGS = -exclude top:* -exclude bottom:*`、`PDN_TCL = .../gpu_pdn_no_macro.tcl`、`GPL_TIMING_DRIVEN=0`、`GPL_ROUTABILITY_DRIVEN=0`
- **未做**：9000 的平面 floorplan/GP（18:20 被用户要求停止；停止时正在 2_1 floorplan 的 wire-load repair，注意：`gpu_flat_gp.sh` 没有导出 `STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1`，恢复时应补上，否则 5 万个 endpoint 的 repair 会跑很久）
- 9000 的 split 尚未计算；用 `split9000.tcl` 在 GP 完成后取 50% 中位线即可
- 9000 的 partition/prepare/blocks/top/STA 均未开始

---

## 4. 关键脚本（工作区根目录，均为本次新增，未改原包）

运行/驱动：

- `validate_recheck.py`（1000 条对比）、`find_missing.py`
- `gpu_partition_stage.py`（切割 + stage completion；支持 split 与 knobs）
- `gpu_prepare_blocks.sh`（4 块配置生成；`--flat-budgets 2.7 --fixed-budget 2.7 --rc-scale 1.1 --setup-margin 0.6 --keepout-reach 120`）
- `gpu_block_run.py`（单块 ORFS route+finish+abstract + 审计 + completion.json）
- `gpu_blocks_driver.py` / `gpu_blocks_all.sh`（4 块，两两并行；`STUDENT_MINI_BLOCK_DRT_BATCH=32`）
- `gpu_top.py`（prepare_top + 顶层 P&R）、`gpu_sta.py`（全芯片 STA）
- `gpu_evidence.py`（汇总 signoff JSON）
- 平面：`gpu_flat_place.sh`、`gpu_flat_gp.sh`、`set_die9000.sh`、`gen_ring_placement.py`
- 环境/排障：`build_openroad9.sh`、`apply_drt_patch.sh`、`patch_*.py/sh`、`stop_all.sh`

工作区 `backup-progress/` 内容：

- `rtl/gpu-rtl-recheck.json`
- `partition-mincut/`（d0e2 completion + nets/ports/macros/partition.log）
- `partition-timing/`（5a50 同上）
- `blocks-7400/`（summary、common.mk、top.v、4 个块的 config/sdc/io/macro-placement/budgets/chip_pins）
- `macro-ring-7400.tcl`、`macro-ring-9000.tcl`、`macro-insts.txt`、`flat-config.mk`、时序边界 completion.json

WSL 侧重要产物（重排目录时请勿删除）：

- `/home/ywt/gpu-resignoff/sources/`（我们的工作副本，含 build/、patched scripts、integration/）
- `/home/ywt/gpu-resignoff/results/gpu-rtl-recheck.json`
- `/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-quadrant-partition/{5a50…,d0e2…}/`
- `/home/ywt/gpu-resignoff/sources/build/openram/vortex-banked/`（宏 LEF/GDS/LIB，已打 pin tab）
- `/home/ywt/src/orfs-clean-aabf2a/flow`（ORFS+OpenROAD 源码/build）、`/home/ywt/tools/vortex-tools`
- `/home/ywt/src/vortex`、`/home/ywt/src/OpenRAM-1.2.50`

---

## 5. 恢复步骤（9000 路线）

1. 确认环境干净：无 `wsl --shutdown` 循环、无 CPU podman、`free -g` ≥ 10 GB、`df -h /` 充足。
2. 平面 floorplan + GP（注意补 `STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1`）：
   ```
   STUDENT_MINI_SKIP_FLOORPLAN_REPAIR=1 make floorplan place …（或 gpu_flat_gp.sh 加该变量）
   ```
   目标：`results/sky130hd/vortex_physical_top/gpu-flat-fault/3_3_place_gp.odb`
3. 计算 9000 split：
   ```
   openroad -exit /mnt/c/.../split9000.tcl   # 输出 SPLIT xb ymed xt ymed
   ```
4. 切割（写入 `gpu_partition.sh` 的 SPLIT，`STUDENT_MINI_CRIT_THR=1e9`）：
   ```
   bash gpu_partition3.sh   # 或改 gpu_partition.sh 的 SPLIT 后运行
   ```
5. 生成块（`gpu_prepare_blocks.sh`，把 `--die 7400` 改为 `--die 9000`）：
   ```
   python3 scripts/prepare_student_mini_gpu_quadrants.py --partition <PASS dir> \
     --flat-config build/student-mini/gpu-flat-fault/config.mk \
     --out build/student-mini/gpu-blocks-v1 --die 9000 \
     --flat-budgets 2.7 --fixed-budget 2.7 --rc-scale 1.1 --setup-margin 0.6 \
     --keepout-reach 120 --timing-gpl-blocks LR UL
   ```
6. 块 P&R（两两并行）：`bash gpu_blocks_all.sh`；每块产出 `sources/build/student-mini/gpu-block-physical/q*/completion.json`
7. 顶层：`python3 gpu_top.py <blocks> <partition completion.json>`
8. 全芯片 STA：`python3 gpu_sta.py`
9. 证据：`python3 gpu_evidence.py` → `results/gpu-physical-signoff.json`
10. 报告：按 5 列口径（本会话未产出最终报告；用户重排目录后再定模板）。

---

## 6. 已知缺口 / 风险（如实记录，不能当作通过）

1. **SRAM 宏视图**：电源引脚无几何（PDN 宏网格被移除，仅 logical global_connect）；信号引脚为 met4 边界 tab 的视图级提升。SRAM 内部电源/信号连通性**不在**本次物理证据内。
2. **块级时序预算**：flat 仅为 GP-only，arrival 不可用；块预算用固定 2.7 ns（`--fixed-budget`）并在 [0,10] 裁剪。块级 WNS 必须由块 `6_report.json` 实测值报告，不能声称达标。
3. **7400 块 DRC 无法收敛**（met2 short/spacing 90k 量级）；9000 方案尚未验证。
4. 外部 opencode 会话的 `wsl --shutdown` / CPU podman 任务会反复破坏长任务；恢复前必须确认已停止。
5. `--rc-scale 1.1` 所需的 `pre_global_route_calibrated.tcl` 在冻结包中缺失，已重建为 `rc_calibrated.tcl` + `grt_allow_congestion.tcl` 的 source 包装。
6. `integration/student-mini/gpu_constraint.sdc` 冻结包缺失，已按 `ppa/common/constraint.sdc` + `eco_chip_io.tcl` 描述重建（0.5 ns I/O、虚拟 io_clock 4.5 ns）。
7. 切割脚本性能修补：跳过 fanout > 512 的全局网、feedthrough 轮次上限 6、`stdbuf`/行缓冲；否则 90 分钟不收敛。
8. 切割/块配置中的 `pin tab` 与 `PDN 无宏网格` 是重建偏差；最终报告必须单列“已知缺口”，不能计入 DRC/天线/时序通过。

---

## 7. 停机时状态

- 所有 OpenROAD/ORFS/Yosys/Verilator/podman 进程已停止（`ps` 无匹配，内存 11 GB 空闲）。
- 9000 平面 flow 停在 `2_1_floorplan` 的 wire-load repair（无 2_1_floorplan.odb 输出）。
- 7400 的两份分区与块配置保留；7400 的块 P&R 结果已删除。
- 工作区根目录新增脚本/文档；`backup-progress/` 已生成；`sources/` 原包文件未改动（仅 `sources` 的 WSL 工作副本被修补）。

---

*本快照由会话在用户要求“停止所有工作并保存工作进度”时生成；恢复时请先读本文件与 `progress-resignoff.json`。*
