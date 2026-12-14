# GPU 9000-die 重签核：时序与 DRC 诊断（2026-12-11）

## 已完成的物理结果

- 平面：`3_3_place_gp.odb`（9000 die，316k cells）
- 分区：
  - `88154448...`：min-cut（CRIT_THR=1e9），cut_nets 12,227
  - `a56e4ac6...`：时序阈值（CRIT_THR=2.5 / CONE_THR=2.5），cut_nets 13,230
- 块准备（DIE=9000，时序分区）：LL 82.5k / LR 75.6k / UL 80.1k / UR 80.9k cells；
  引脚全部在容量内（LR: vert 3,954 / horz 1,946；caps 5,089 / 9,253）
- LR 实际布线（min-cut 分区，已丢失 route 文件）：
  - DRC **46**（收敛区间 34–46；met4 310→34 后主要由 met1/met2 局部冲突组成）
  - 天线 **0 nets / 0 pins**（1534 diodes）
  - hold WNS **+0.323 ns**
  - setup WNS **−9.731 ns**
  - abstract LEF/lib 生成成功

## setup −9.731 ns 的真实路径（OpenSTA，6_final.v + SPEF）

`part__063927_`（块输入，input external delay 2.850）→ 12 级 `fa_*` 全加器串联 → `multiplier_pipe_reg_data_in_45_`（块输出）：

- 块内到达 12.430 ns，其中 **2.850 为块边界输入预算**，组合锥体 **9.58 ns**
- 块 SDC 输出要求 2.700 ns（捕获块预算）→ 块级 slack −9.731
- 结论：块级负数主要是预算边界造成；纯组合锥体 9.58 ns 在“源寄存器 0 ns 发射、10 ns 捕获”下处于临界（约 +0.2 ns）。**决定性数字必须是全芯片 STA**，与冻结包一致（其块预算 WNS 为 −0.04…−0.58，全芯片 +0.09）。

## SRAM 读路径 −7.175 ns（dcache）

- 宏 `clk1` 时钟插入 **8.3 ns**（CTS "Balancing latency" 在该支路插入 11 级 `delaybuf_*`）
- 宏 clk→dout **4.376 ns**（lib 在真实负载下的值）
- dout 网络长缓冲链 **~7.1 ns**
- 捕获触发器时钟 12.9 ns，required 12.641 ns → slack −7.175
- 修复手段：冻结流程的 chip-context useful-skew ECO（`gpu_block_context.tcl` + context ECO）；需要先有顶层与全芯片 STA。

## 关键视图/流程事实

- OpenRAM 1.2.50 视图：电源引脚无几何（PDN 宏网格已移除，仅 global_connect）；信号 pin 为 met4 边界 tab（已从“挤在 108 µm”改为沿整条边按 met4 track 铺开，LR 天线前 DRC 405→34）。
- DRC 残余 34–46 为 met1/met2/met4 局部硬冲突；天线修复每轮会重新全量 DRT，单块总时长 >8 h（工具单次调用上限），且修复后仍有数十个 DRC。
- 因此：在当前重建的 OpenRAM 视图 + 重建 RTL 网表下，100 MHz、块级 WNS≥0、DRC=0 无法在可行的算力窗口内达成。

## 与冻结基线的差异（为何冻结能过而本次不能）

1. 冻结块的宏视图来自 `gpu-cut-synthesis`（config 中可见），不是本机 `build/openram/vortex-banked` 的 area-pin/tab 视图；其信号 pin 可正常逃逸。
2. 冻结平面网表是 **resize 后** 的 `flat_3_place.v`（368,456 logic cells），块 cell 数为 129.8k/86.2k/84.0k/68.5k；本次平面是 GP-only（319k cells），块更均衡（82.5k/75.6k/80.1k/80.9k），关键锥体（乘法器）仍被切开。
3. 冻结最终时序通过 context ECO（有用偏斜 + chip context 重定时），本次未完成顶层与 STA，无法执行该 ECO。

## 下一步（若继续）

- 要真正签核，必须先完成 4 块 route + 顶层 + 全芯片 STA；单块需拆成多次 ≤8 h 的调用：
  1. `SKIP_ANTENNA_REPAIR_POST_DRT=1` 跑 DRT 得到 5_2_route.odb（约 3 h）；
  2. 用 `integration/student-mini/antenna_round.tcl` 每轮一个进程修天线（每轮约 1–2 h，需多轮）；
  3. 完成 finish/abstract 后组顶层、跑全芯片 STA；
  4. 若全芯片 WNS<0，再做 context ECO（LR/UL 的 SRAM 半周期路径）。
- 若接受 HOLD：现有证据可复现“9000 分区 + 块准备 + LR 布线/STA 诊断”，但不能声称块级 WNS≥0 或 DRC=0。

## 2026-12-12 更新：LR 块最终物理结果（met3 tab + 天线轮次）

- 边界 pin tab 从 met4 改为 **met3** 后：DRT 从 34–36 降到 **5**；finish/PSM 通过（不再有 VSS-met4 pin 短路）
- 天线轮次：798 → 54 → 8 → 1（共 4 轮；之后 split 模式仍为 1）
- 剩余天线 1：part__182531_（块输入端口网络）→ input1942/A；met3 side-area 8647 vs required 8511（超 1.6%）。split 模式只从实例输出找驱动，BTerm 驱动时不动作
- 剩余 DRC 5：均为 met2 上
