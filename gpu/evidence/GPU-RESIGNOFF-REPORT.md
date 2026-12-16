# GPU-only 物理重签核报告（9000 die，100 MHz）

2026-12-14（2026-12-16 更新：顶层 GRT 已跑通，DRT 因顶层通道拥塞不收敛）

## 1. 结论摘要

- **块级 DRC 可以归零**：LR、LL、UR 均为 **0**，UL 为 **1**（32×256 宏的 met2 穿透热点，换 seed/重布均未消除）。
- **天线**：LR 2、LL 1、UL 1、UR 5（共 9 条，均为稀疏 GP 放置下 met1/met3 side-area 长线；`edfxtp` 无更大驱动、已带二极管的网络被 repair 拒绝再加）。四条都没有达到 0。
- **全芯片 STA（10 ns）**：setup **−19.099 ns**、TNS −12644；hold **+0.254 ns**。此结果使用四块**真实布线 SPEF**，但顶层因布线未完成而**未标注顶层寄生**（理想线），所以真实值只会更差。
- **顶层布线状态（2026-12-16 更新）**：OpenROAD 的 `saveGuides`/`estimate_parasitics` 空层崩溃已通过本地补丁消除，chip pin 越界/半边出 die 问题已修正，top GRT 可以完成并生成 `5_1_grt.odb`/`route.guide`；但 top **详细布线不收敛**（705k–1.6M violation at 10%），原因是重建顶层有 19,285 nets / 25,116 block pins（冻结 top 为 9,217 nets / 15,860 signal pins），100 µm 通道容量不足，GRT overflow 穿过 block 内部 met1–met4，DRT 触发宏 OBS 海量 violation。详见 `top-route-attempts.md` / `top-route-attempts.json`。
- **没有达到 100 MHz**。冻结基线的 +0.090 ns 依赖其 **resized 网表 + chip-context useful-skew ECO**，本次 GP-only 重建没有复现这两者。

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

## 5. 全芯片 STA（真实块 SPEF，顶层理想线）

- setup **−19.099 ns**，TNS −12644.094；hold **+0.254 ns**，TNS 0。
- 最差路径（`gpu/evidence/fullchip-sta/worst-path.txt`）：
  UL icache `vortex_sp_32x256_w1` 的 `clk1` → `dout1[15]` → 缓冲链 → `core_rsp_queue` 触发器。
  `clk1` 在 10.906 ns 才到达（顶层时钟树 + 块内时钟树 + **16 级 `delaybuf`**），`clk1→dout1` 2.724 ns，再加约 5 ns 缓冲链 —— 即已知的 **SRAM 半周期/时钟插入延迟**问题。
- 其后 −12.45/−12.33/−12.31 ns 为跨块路径（UL issue → LL 乘法器流水）。
- 顶层寄生未标注是**乐观**处理；真实 WNS 会更差。

## 6. 顶层布线阻塞（2026-12-16 更新）

- 之前的 `saveGuides` / `estimate_parasitics` 空层崩溃已通过本地 OpenROAD 守卫补丁消除（`openroad-guide-crash-fix.md`），GRT 已可完成。
- chip pin 越界已修：175 个额外芯片引脚 y 原在 die 外（9001–9238 µm），移到左边空闲轨道 5763–5999.64 µm；左右边界引脚中心移到 x=0.5 / 8999.5，避免 pin 图形一半在 die 外触发 `DRT-0218`。
- 顶层 GRT 在开启 `extendObstructions` met5 保护（`student_mini_top_met5_guard`）和跳过增量 repair/GRT 天线修复后可以完成（5 次迭代约 82 s，30 次约 4823 s），但详细布线仍不收敛：
  - 重建顶层为 19,285 nets / 25,116 block pins / 29,681 instances（其中 24,427 tap cell、5,231 signal cell）；冻结 top 仅 9,217 nets / 15,860 signal pins / 20,215 stdcells。
  - 最终 30 次迭代 `route.guide` 仍有 5,964 个 net 以 met1–met4 深入 block 内部（63,903 个 guide rect：met4 40,712、met3 11,409、met2 6,751、met1 5,031）；这是 `-allow_congestion` 对 100 µm 通道容量不足的 overflow，因为 met5 只能水平走线，无法承担通道内长竖向穿越。
  - DRT 首次迭代 10% 分别为 705,088 violations（5 次迭代 run）与 1,603,064 violations（30 次迭代 run，已中止），无法在可接受时间内收敛。
- 因此仍没有顶层 `6_final.v/.spef/.sdc`；完整尝试记录与工作区/日志路径见 `top-route-attempts.md`、`top-route-attempts.json`、`top-route-fixes/`。

## 7. 与冻结基线对比

| 项目 | 冻结发布 | 本次重建 |
|---|---|---|
| 块 DRC | 0 | 0/0/1/0 |
| 天线 | 0 | 2/1/1/5 |
| 全芯片 setup WNS | +0.090 ns | **−19.099 ns（顶层理想线）** |
| 全芯片 hold WNS | +0.178 ns | +0.254 ns |
| 顶层布线 | 完成 | OpenROAD 崩溃 |
| 净表 | resized（368k cells） | GP-only（319k cells） |
| 时序收敛手段 | context useful-skew ECO | 未执行 |

## 8. 差距根因

1. **网表不同**：冻结块来自 resized + 切分网表（块 cells 129.8k/86.2k/84.0k/68.5k），本次是 GP-only 平面网表（82.5k/75.6k/80.1k/80.9k）。GP-only 未做面向 10 ns 的 resize/时序驱动重布局。
2. **未做 context ECO**：SRAM 读路径的 16 级 `delaybuf` 与顶层时钟延迟需要冻结流程的 chip-context useful-skew ECO；本次顶层未布通，无法执行。
3. **顶层布线 bug**：OpenROAD 在 9000 die 顶层 GRT 崩溃，导致顶层 SPEF 缺失。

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
# 顶层
bash gpu/tools/gpu_top_prepare.sh --allow-known-gaps
bash gpu/tools/gpu_top_run.sh          # 当前在 OpenROAD GRT 崩溃
# 全芯片 STA（回退：顶层理想线）
bash gpu/tools/gpu_fullchip_sta_est.sh
```

## 10. 证据索引

- 宏视图：`obs-fragmentation-fix.md`、`macro-shift-fix.md`、`block-view-fix.md`
- 顶层 GRT/DRT 尝试：`top-route-attempts.md`、`top-route-attempts.json`、`top-route-fixes/`（最终 hook、config、io 补丁脚本、OpenROAD met5 补丁、尝试记录）
- 块：`lr-9000-final/`、`ll-9000-final/`、`ul-9000-final/`、`ur-9000-final/`（各含 6_final.v/spef/sdc、LEF/lib、5_2_route.odb、accept.json、antenna.json）
- 全芯片：`fullchip-sta/`（fullchip.rpt、worst-path.txt、sta-est.log、top.v、top-make.log）
- 机器可读汇总：`gpu-physical-signoff.json`
- 早期诊断：`gpu-9000-timing-diagnosis.md`
