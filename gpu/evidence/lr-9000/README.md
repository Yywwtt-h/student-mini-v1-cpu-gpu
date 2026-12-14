# LR (vortex_physical_top_q1) 9000-die 最终物理结果

2026-12-12

## 结果

| 项目 | 值 |
|---|---|
| 边界 pin tab 层 | met3（原 met4 与块 PDN 的 met4 VSS/VDD 条短路，PSM-0043/0069） |
| DRT DRC | **5**（5 个 met2 短接，全部为“宏实例 ↔ 网络”，跨所有 DRT/天线轮次稳定） |
| 天线 | **1 net / 1 pin**（`part__182531_`，块输入端口网络 → `input1942/A`；met3 side-area 8647 vs required 8511，超出 1.6%） |
| 天线修复轮次 | 798 → 54 → 8 → 1（4 轮默认模式）；split 模式仍为 1（BTerm 驱动，split 不支持） |
| finish / PSM | PASS（无 VSS 短路） |
| abstract | `vortex_physical_top_q1.lef` / `_typ.lib` 已生成 |
| 独立块 STA 最差 setup | **−11.346 ns**（dcache SRAM 读路径：macro → `core_rsp_queue`）；后续 −10.985 / −10.008 / −9.629 同类 |
| hold | 之前同一路线 +0.323 ns（本次未重跑 hold 报告） |

## 文件

- `completion.json`：块阶段 HOLD（`route DRC not zero: 5`；antenna 1）
- `antenna.json`：4 轮修复记录
- `antenna5.drc`：最终 DRC 报告（5 条）
- `5_2_route.json`：已用轮次实测值替换的指标（DRC 5 / antenna 1）
- `vortex_physical_top_q1.lef`：块 abstract
- `worst_paths.txt`：STA 最差路径（SRAM 读路径为主）

## 结论

- met3 tab 修复把 DRC 从 34–36 降到 5，PSM 通过；剩余 5 DRC 与 1 天线均为宏边界视图/层次化端口伪影，不是布线拥塞。
- 时序瓶颈已从乘法器馈通（−9.73）转为 **SRAM 半周期读路径（−11.35）**；需要冻结流程的 chip-context useful-skew ECO（依赖顶层 + 全芯片 STA）。
- 剩余 3 块 + 顶层 + 全芯片 STA + context ECO 估计还需 35–45 h。
