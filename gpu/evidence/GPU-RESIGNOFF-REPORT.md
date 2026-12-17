# GPU-only 物理重签核报告（9000→10000 die，100 MHz）

2026-12-14（2026-12-16 顶层 GRT 修复；2026-12-17 **v3 宽通道+PDN 对齐：顶层 DRC 0、天线 0、PDN PASS、真实顶层 SPEF**）

> 评分用综合报告（优化/正确性/手算对照/条件/图/证据索引）见 [`GPU-FINAL-REPORT.md`](GPU-FINAL-REPORT.md)。本文件是物理重签核的详细记录。

## 1. 结论摘要

- **块级 DRC**：LR、LL、UR 为 **0**，UL 为 **1**（32×256 宏的 met2 穿透热点，换 seed/重布均未消除）。
- **天线（block）**：LR 2、LL 1、UL 1、UR 5（共 9 条，均为稀疏 GP 放置下 met1/met3 side-area 长线），块残余未清零；**顶层天线经 7 轮修复已清零（0 nets / 0 pins）**。
- **顶层物理（2026-12-17 v3）**：top die **10000 µm**、十字通道 **843.88 µm**，block 位移为 met5 电源条带 27.2 µm 节距整数倍（低侧 +136.0 µm、高侧 +870.4 µm）。顶层详细布线 18 轮收敛到 **DRC 0**（wirelength 14,768,125 µm），随后 7 轮天线修复（762→49→8→3→1→1→1→0）得到 **DRC 0 / antenna 0**；`finish` PSM **PASS**（VDD/VSS 全连通，IR 0.02%），生成真实顶层 `6_final.v/.spef/.sdc/.def`，官方审计状态 **PLATFORM_PHYSICAL_ROUTE_STAGE_PASS**（macro pins reached 24,165 / unrouted 0，floating 943）。
- **全芯片 STA（10 ns，v3 final 真实顶层 SPEF + 四块真实 SPEF）**：setup WNS **−19.302 ns**（TNS −16,805.186），hold WNS **−1.511 ns**（TNS −82.407）。v3 无天线修复前为 −19.328 / −1.648；真实顶层 RC 下 hold 为负。
- **没有达到 100 MHz**。冻结基线的 +0.090 ns 依赖其 **resized 网表 + chip-context useful-skew ECO**，本次 GP-only 重建没有复现这两者；块残余 DRC/天线与时序仍未闭合。

## 2. 环境

- ORFS `aabf2a39`、OpenROAD `90e29809c3`（含 DRT batch 补丁）、OpenSTA 3.1.0、Yosys 0.69、Verilator 5.050、Vortex `b8c5a24`、OpenRAM 1.2.50。
- 9000 die，四象限 4426.12 µm 块，channel 100 µm；块信号仅 met1–met4，met5 留给顶层。
- 功能重放：1000/1000 PASS，30 条总线故障正确 `BUS_ERROR`（`results/gpu-rtl-recheck.json`）。

## 3. 宏视图修复（可复现）

### 3.1 边界 met3 引脚
OpenRAM pristine LEF 的每个信号脚的原始内部 pin 位于宏自身 met1–met4 obstruction 之内，详细布线从内部脚逃逸会短路。`promote_macro_pins_spread.py` 删除原始内部 PORT，只保留 obstruction 外的 met3 边界 tab（上下两条）。890 个内部形状被移除，引脚数不变。

### 3.2 OBS 条带化（关键）
FastRoute 的 `addVerticalAdjustments` / `addHorizontalAdjustments` 对一个宽障碍**只阻塞首末两个 gcell 列/行**，内部列显式 `reduce=0`。OpenRAM 把 met1/met2/met4 障碍写成**单个整块矩形**，于是 met2 竖线可从宏中间穿过（LR 的 5 条 `macro_rdata` met2 短路，bbox 高度恰为 OBS 高度）。`fragment_macro_obs.py` 把每个 OBS 矩形沿层方向切成 ≤1 µm 条带（并集与原矩形完全相同，物理障碍不变）。切分后 LR 的 guide 绕宏走，**DRC 5/7 → 0**。

### 3.3 宏内移
分区把宏贴在块 die 边（`x=20`，离核心边界仅 ~10 µm），`mem_req_data_o` 等总线被挤在 ~8 µm 缝里穿宏（LL 110 条、UL 1 条）。把宏整体内移：LL `+200 µm` x；UL/UR `(+200,−200) µm`。LL 穿宏 guide 18→9，GRT 天线 624→19，**DRC 110 → 0**。

## 4. 块级结果

| 块 | DRC | 天线 | block setup WS (ns) | block hold WS (ns) | 备注 |
|---|---|---|---|---|---|
| q1_LR | **0** | 2 | −9.216 | +0.283 | |
| q0_LL | **0** | 1 | −7.785 | +0.291 | 宏 +200 µm |
| q2_UL | 1 | 1 | −20.128 | +0.307 | 宏 (+200,−200)；FPU 重 |
| q3_UR | **0** | 5 | −8.753 | +0.303 | 宏 (+200,−200) |

- 四块 finish/PSM 均 PASS（VDD/VSS 全连通，IR ≤0.18%），abstract LEF/lib 已生成。
- block setup/hold 是**块边界预算**数字，不是芯片签核。
- 天线轮次使用 `STUDENT_MINI_ANTENNA_ITERS=6`（单进程多轮 repair）：LL 669→37→1（2 轮），LR 需要 8 轮，UR 223→12→2→2→5（震荡）。

## 5. 全芯片 STA

### 5.1 v3 最终真实顶层 SPEF + 四块真实 SPEF（2026-12-17，当前签核视图）

- setup **−19.302 ns**，TNS **−16,805.186 ns**；hold **−1.511 ns**，TNS **−82.407 ns**。
- 顶层 `6_final.spef`（OpenRCX，786,999 wires/22,221 nets，含 1298 个 antenna cell 的最终 DRC0/天线0 数据库；`fullchip-sta-v3/6_report.json` 的 `finish__design__nets=22221` 与 `top-route-v3.json` 一致）与四块 `6_final.spef` 均为真实布线寄生；报告见 `fullchip-sta-v3/fullchip.rpt`。
- 加宽顶层通道后真实顶层 RC 也导致 hold 违例（此前顶层理想线回退值为 +0.254 ns）。

### 5.2 早期回退（仅块真实 SPEF，顶层理想线）

- setup **−19.099 ns**，TNS −12644.094；hold **+0.254 ns**，TNS 0。
- 最差路径（`gpu/evidence/fullchip-sta/worst-path.txt`）：
  UL icache `vortex_sp_32x256_w1` 的 `clk1` → `dout1[15]` → 缓冲链 → `core_rsp_queue` 触发器。
  `clk1` 在 10.906 ns 才到达（顶层时钟树 + 块内时钟树 + **16 级 `delaybuf`**），`clk1→dout1` 2.724 ns，再加约 5 ns 缓冲链 —— 即已知的 **SRAM 半周期/时钟插入延迟**问题。
- 其后 −12.45/−12.33/−12.31 ns 为跨块路径（UL issue → LL 乘法器流水）。
- 顶层寄生未标注是**乐观**处理；真实 WNS 更差。

## 6. 顶层布线（2026-12-17 v3 最终）

- OpenROAD `saveGuides`/`estimate_parasitics` 空层崩溃已通过本地守卫补丁消除（`openroad-guide-crash-fix.md`），chip pin 越界修复见 `top-route-attempts.md`。
- 9000 die + 100 µm 通道方案 DRT 不收敛；改用 **10000 µm die、843.88 µm 十字通道**，并令 block 位移为 met5 电源条带 27.2 µm 节距整数倍（低侧 +136.0 µm=5×27.2，高侧 +870.4 µm=32×27.2），使 top PDN 与 block PDN 对齐。
- v3 顶层结果：
  - 初始 **DRC 0**（DRT 18 轮收敛：36,416 → … → 57 → 0），顶层 wirelength 14,768,125 µm，vias 129,901。
  - 7 轮 post-route 天线修复：762→49→8→3→1→1→1→**0**（第 5 轮 split 修复 net7174 后新 net6872 轻微违例，第 6 轮修复 net6872 后新 net6889 轻微违例，第 7 轮清零），最终 **DRC 0 / antenna 0 nets / 0 pins**，最终 finish 含 1298 antenna cells。
  - `finish` `6_report` PSM **PASS**（VDD/VSS 全连通，worst IR 0.27 mV / 0.02%），`6_final.v/.spef/.sdc/.def` 已生成。
  - 官方 reaudit：`PLATFORM_PHYSICAL_ROUTE_STAGE_PASS`，route_metrics drc=0/antenna_nets=0/antenna_pins=0；macro audit macros 4，supply 8/8，signal pins 25,108，reached 24,165 / not_reached 0，unrouted 0，floating 943。
- 完整记录：`top-route-v3.md`、`top-route-v3.json`、`fullchip-sta-v3/`、`top-route-fixes/antenna_repair_rounds.json`；早期尝试见 `top-route-attempts.md/json`。

## 7. 与冻结基线对比

| 项目 | 冻结发布 | 本次重建（v3 final） |
|---|---|---|
| 块 DRC | 0 | 0/0/1/0 |
| 天线 | 0 | block 2/1/1/5（9 条残余）+ top **0** |
| 全芯片 setup WNS | +0.090 ns | **−19.302 ns（真实顶层+块 SPEF）** |
| 全芯片 hold WNS | +0.178 ns | **−1.511 ns（真实顶层+块 SPEF）** |
| 顶层布线 | 完成 | DRC 0 / antenna 0 完成 |
| 顶层 PDN | 连通 | PSM PASS（IR 0.02%） |
| 净表 | resized（368k cells） | GP-only（块 82.5k/75.6k/80.1k/80.9k） |
| 时序收敛手段 | context useful-skew ECO | 未执行 |

## 8. 差距根因

1. **网表不同**：冻结块来自 resized + 切分网表（块 cells 129.8k/86.2k/84.0k/68.5k），本次是 GP-only 平面网表（82.5k/75.6k/80.1k/80.9k）。GP-only 未做面向 10 ns 的 resize/时序驱动重布局。
2. **未做 context ECO**：SRAM 读路径的 16 级 `delaybuf` 与顶层时钟延迟需要冻结流程的 chip-context useful-skew ECO。
3. **块残余未清零**：UL DRC 1 与块天线 9 条仍存在；顶层 DRC/天线/PDN 已闭合。
4. **顶层通道**：9000 die 的 100 µm 通道不足，已通过 10000 µm + 843.88 µm 通道 + PDN 对齐解决 DRC/PDN/顶层天线；时序仍需 ECO/resized 网表。

## 9. 复现

```
# 宏视图
python3 gpu/tools/promote_macro_pins_spread.py
python3 gpu/tools/fragment_macro_obs.py <build/openram/vortex-banked/*/*.lef>
python3 gpu/tools/shift_block_macros.py q0_LL 200 0
python3 gpu/tools/shift_block_macros.py q2_UL 200 -200
python3 gpu/tools/shift_block_macros.py q3_UR 200 -200
# 块
python3 gpu/tools/gpu_block_run.py <block config> <key> <macros>
STUDENT_MINI_ANTENNA_ITERS=6 python3 gpu/tools/gpu_antenna_rounds.py <key> 2
python3 gpu/tools/gpu_block_finish.py <key>
python3 gpu/tools/gpu_accept_block.py <key> --allow-known-gaps
# 顶层 v3（10000 µm die，843.88 µm 通道，PDN 对齐）
# 布局生成见 gpu/evidence/top-route-v3.md；运行命令见 gpu/work/gpu_top_run_v3.sh
# 全芯片 STA（v3 真实顶层 SPEF + 块 SPEF）见 gpu/evidence/fullchip-sta-v3/
```

## 10. 证据索引

- 宏视图：`obs-fragmentation-fix.md`、`macro-shift-fix.md`、`block-view-fix.md`
- 顶层 v3 结果：`top-route-v3.md`、`top-route-v3.json`、`fullchip-sta-v3/`（fullchip.rpt、6_report.json、5_2_route.json、audit.log、completion.json）
- 顶层修复与早期尝试：`top-route-attempts.md`、`top-route-attempts.json`、`top-route-fixes/`
- 块：`lr-9000-final/`、`ll-9000-final/`、`ul-9000-final/`、`ur-9000-final/`（各含 6_final.v/spef/sdc、LEF/lib、5_2_route.odb、accept.json、antenna.json）
- 早期全芯片回退：`fullchip-sta/`（fullchip.rpt、worst-path.txt、sta-est.log、top.v、top-make.log）
- 机器可读汇总：`gpu-physical-signoff.json`
- 早期诊断：`gpu-9000-timing-diagnosis.md`
