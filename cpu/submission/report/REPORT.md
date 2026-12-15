# CPU 个人设计与分析报告（工作稿）

> 范围：本报告只包含 CPU 侧材料；GPU 侧由另一工作区提供后再合并。
> 当前是已有实测证据的工作稿；尚未完成的实验在对应位置明确标注，不补写结果。

## 1. 设计对象与条件

- CPU：VexRiscv RV32IM，4 KiB I/D cache，profile `VexRiscv_Full_4k`（`release/SPEC.json`）。
- 基线：`release/` 冻结基线；不改写冻结发布包。
- 优化：CPU NanoChat P3 fast-numeric 固件/算法路径；CPU RTL 不变。
- 物理实现：CPU A2 独立平坦实现，13 个 ROM bank 硬宏 + 15 个 SRAM 宏，sky130hd。
- 测试与签核条件（已核实部分）：
  - STA/功耗库角：`tt_025C_1v80`，电压 1.8 V，温度 25 °C，时钟 100 MHz（10 ns）（`cpu/assets/data/summary/power_per_seed.csv`、A2 配置）。
  - PDK/平台：`sky130hd`，OpenROAD `90e29809c3d41f5ad289576e4c0c05b80c700bcd`，Yosys 位于 `/home/ywt/tools/vortex-tools/yosys/bin/yosys`。
  - 翻转率来源：已有门级功耗回放使用 SAIF 活动窗口，例如 `cpu/assets/power/p3-seed01/window.saif.gz`；汇总标注率 98.576%，未标注 1.424%（`cpu_power_summary.json`）。最终 A2 新网表的活动率功耗回放尚未补测。

## 2. A 合规与正确

### A1 SPEC 与数值语义

来源：`release/SPEC.json`（SHA-256 见 `cpu/submission/results/a1_a2_evidence.json`）。

| 检查点 | 已有证据 | 状态 |
|---|---|---|
| A1.1 数据类型 | SPEC 定义 INT8 输入、INT32 累加、Q5.11 score、Q1.15 exp、BF16 output；`numeric` 段要求 bit-exact | 符合；报告中列出 SPEC 字段来源 |
| A1.2 数值范围 | SPEC 含 `splits=[1,2,4]`、`max_hidden=16`、`max_intermediate=16`、`routed_experts=2`、`active_experts=1`；CPU 记录有 `int8-max/min`、`saturate-max/min`、`scale-*`、`four-splits` 等场景 | 基线 1000/1000 PASS；最终物理网表边界矩阵待补 |
| A1.3 舍入与饱和 | `rne-positive-even/odd`、`rne-negative-even/odd`、`saturate-max/min` 场景；`course_bf16_rne_bits` 与 Q5.11/Q10.22 RNE 算法见 `design.md` | 基线 1000/1000 PASS；P3 快速路径有 12/12 host 位级一致与 RTL 11-token 一致 |
| A1.4 版本绑定 | `release/SPEC.json`、`cpu/assets/data/golden/manifest.json`、`nano/model-card.json` 的 SHA-256 已记录在 `a1_a2_evidence.json` | 核心输入已绑定；工具链完整版本表待补 |

### A2 算子正确性

标准答案：`cpu/assets/data/golden/vectors.jsonl`，逐位对比 `output_bits`。
已有基线 CPU 资产（`cpu/assets/data/records/cpu.jsonl`）来自冻结基线 RTL/协议回放：

| 类别 | 题目数 | 通过 | 说明 |
|---|---:|---:|---|
| 01-12 基本功能 | 360 | 360 | 含 3 个算子 |
| 13-24 数值边界 | 360 | 360 | 含 RNE 与饱和场景 |
| 25-30 布局与非法输入 | 180 | 180 | 含非法 scale/协议场景 |
| 31+ 协议与恢复 | 100 | 100 | `cpu-protocol-run`/RTL 回放 |
| 合计 | **1000** | **1000** | golden 逐位比较 0 不一致（`a1_a2_evidence.json`） |

四处矩阵状态（按清单要求：优化前 RTL、优化前布线后网表、优化后 RTL、优化后布线后网表）：

- 优化前 RTL：已有 `cpu.jsonl` 1000 条 PASS。
- 优化前布线后网表：尚无同一 1000 题全量记录；已有基线物理 top 网表/功耗回放证据，需补齐矩阵运行。
- 优化后 RTL：已有 P3 单题 Q&A、12/12 NanoChat preflight、12/12 交互回放；尚无全量 1000 题记录。
- 优化后布线后网表：最终 A2 网表/SDF 已闭合并产出（见下），但尚无全量 1000 题记录与完整 Icarus SDF 11-token 记录。

**结论**：当前基线侧 A2 证据完整、通过 1000/1000；但四处矩阵的优化后两处及基线网表一处缺失，按清单系数仍需补跑，不能把已有单题/12 题结果冒充全量矩阵。

#### A2 CPU 物理实现收口（2026-12-16）

最终路由状态（`results/final-2026-12-16/README.md`，原始文件在 host `/home/ywt/cpu-resignoff/a2/backup_final/`）：

| 项目 | 结果 |
|---|---:|
| 实际 SPEF setup WNS / TNS | **+0.0290319 ns / 0 ns** |
| 实际 SPEF hold WNS / TNS | **+0.1187213 ns / 0 ns** |
| DRT DRC 违规 | **0** |
| Antenna net/pin 违规 | **0 / 0** |
| 面积/利用率（6_report） | 8,191,850 um^2 / 29% |

关键修复过程（全部日志与脚本已保存）：

1. 从 `backup_iter1` 的 -0.298 ns setup / 0 DRC 状态继续；基线实际 SPEF 与备份一致。
2. ECO1：删除关键宏 `dout1` 路径 106 个串联 `wire*` 中继级，放大 43 个弱驱动单元，拆分 ROM bank06 高扇出地址网（7 个 buf16 分支）；重布 229 条网，0 DRC，setup -0.060 ns（仅 1 个端点）、hold +0.035 ns。
3. ECO2：针对剩余 cache bank0 `dout1[20]` 路径放大 10 个单元；重布 24 条网，0 DRC，setup +0.035 ns、hold +0.035 ns。
4. Antenna 修复：三轮 `repair_antennas` 插入 2156 + 123 + 26 个二极管和 171 + 15 + 7 个 jumper；保留 guide 重布早期两轮以保住 hold，最后一轮 24 条网无陈旧 guide 收敛到 0 DRC/0 antenna。
5. ECO3：修复天线后剩余 6 个 setup 端点；放大 53 个弱驱动单元（ROM builder_grant、`data_mem_quad0` wrdata 输出及近临界 SRAM/cache 路径），重布 134 条网，0 DRC/0 antenna，最终 setup +0.0284 ns、hold +0.1186 ns。

### A3 CPU 小模型

- 12 道冻结题：`cpu/assets/data/nano/sessions.json` 中 12/12 CPU sessions PASS，token 全部一致，backend 为 `vexriscv-rtl`；`cpu/optimizations/p3-cpu-fast-numeric/results/host-preflight-12of12.json` 提供优化后 12/12 token/hidden/logits 位级一致记录。
- 开放问题与诚实性：`interactive/results/chat-sqrt5.txt` 记录 “根号5=？” 输出 token
  `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`，文本“我无法获知实时天气”，没有编造天气等事实。
- 讲清原因：NanoChat 是 11,344 参数的冻结小模型，词表与训练内容有限且没有实时外部检索；其回答受训练分布和参数量限制，遇到实时事实应回答不知道或给出训练分布内的文本。详见 `cpu/assets/data/nano/model-card.json` 与 `design.md`。
- 真实执行：RTL 侧有交互 11-token 记录；最终 A2 布线后网表已修复 2 KiB SRAM wrapper 的功能 ECO（读 bank select 与 read_enable 保持），并编译 Icarus SDF 仿真（`sim_final_fixed/`）：短跑确认首字节在 cycle 4532；同一最终网表（修正 SDRAM bank init 映射后）另用零延迟 Verilator 门级跑完整交互 chat，status=0、11 个冻结 token 全匹配（cycle 10,686,632）；Icarus SDF 完整 11-token 长跑仍在进行（约 40 cycles/s，需多天）。SDF 标注审计：42,423 个时序标准单元全部标注，0 unannotated、0 zero-arc；15 个 SRAM 宏由 `macro_sim_model.v` 显式建模（含 csb1 保持语义与 386 ps 读延迟），53 个 `conb_1` 无时序弧，13 个 ROM bank 为带逐位 clk-to-q 延迟的行为模型。

### A4 复现

- 已有 CPU 资产审计脚本：`cpu/submission/scripts/audit_cpu_evidence.py`。
- 已有 A1/A2 证据生成脚本：`cpu/submission/scripts/build_a1_a2_evidence.py`。
- 已有提交材料自检脚本：`cpu/submission/scripts/verify_submission.py`；当前输出 `all_pass=true`（覆盖基线 1000/1000、最终物理 WNS/TNS/DRC/antenna、SDF 标注；未把尚未完成的长跑/全量矩阵写成通过）。
- 最终 A2 产物和日志：`cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/`；host 原始目录见 README。
- 种子与输入 SHA-256：`cpu.jsonl` 每条含 seed、PRNG、input_sha256；`a1_a2_evidence.json` 记录资产 SHA-256。
- 待补：统一一键运行入口（从工具安装/环境到完整矩阵与 SDF 验证）。

## 3. B 模型与仿真对照

### B1 手算与工具对照

- **B1.1 关键路径逻辑努力手算**：选用最终 A2 最差 setup 路径
  `data_mem_quad0.0.0.bank0/dout1[12] -> build_soc_coursesimsoc_dfi_p0_wrdata[12]`
  （`eco3_sta_setup_paths.rpt`）。STA 逐级延迟为：宏 clk1→dout1 0.4349 ns、
  `mux2_8` 0.3950 ns、`a221oi_4` 0.6290 ns、`nor2_4` 0.0924 ns、
  `clkdlybuf4s15_1` 0.2034 ns，总到达 9.4716 ns，需求 9.5000 ns，裕量
  0.0284 ns。下一步需按真实 liberty 的输入电容/本征延迟代入逻辑努力
  `d = τ(g h + p)` 做逐级手算并与该表并列；目前报告明确标为待补完整数值，
  不把 STA 回抄冒充手算。
- **B1.2 长连线 Elmore 手算**：最终 SPEF 已抽取并保存
  `6_final.spef.gz`；可对宏输出/ROM 地址长网建立分段 RC 梯形并
  `sum R_i C_downstream`，对照 OpenSTA 线延迟。当前工作稿尚未完成数值表，标为待补。
- **B1.3 功耗手算**：已有基线门级功耗窗口（`cpu_power_summary.json`）：
  p1 平均 180.30 mW（动态 179.87、漏电 0.422），p2 180.79 mW，
  p3 184.03 mW；`p3-seed01/power.json` 给出内部 121.80 mW、翻转 48.25 mW、
  漏电 0.422 mW，总 170.47 mW。基于 SAIF 窗口 `DURATION=543140000 ps`、
  `sys_clk` 翻转次数 108628，可计算时钟网等效开关电容
  `C_eff = P_sw / (V^2 f) ≈ 48.25 mW / (1.8^2 × 100 MHz) ≈ 148.9 pF`
  （含 α；时钟翻转功耗单独约 36.33 mW）。完整按节点翻转率加权的
  αCV²f 估算与最终网表功耗回放待补。
- **B1.4 偏差解释**：已有数据支持两类偏差来源：placement 估计与最终
  SPEF 提取的差异（早期布线后 setup -2.32 ns 暴露长宏引脚网 RC 被低估）；
  以及 I-cache/代码体积导致的非局部性能变化（P3 4 列展开使 P3 降低但
  I-bus bytes 2.3M→4.5M，Q&A 10.48M→11.75M cycles）。需要补完整百分比表。

### B2 设计取舍与预测

- **B2.1 先预测**：当前已有 4 列展开失败的实测记录（`design.md`：P3 约
  819,591 cycles 但 Q&A 11.75M cycles），但尚缺“动手前写下的算式和数值”
  原始记录；后续做消融/对比实验前将先写入预测表并保留日期/版本。
- **B2.2 再验证**：已有 P3 fast-numeric 的机制和实测（P3 -45.71%、
  Q&A -18.23%、I-bus -69.69%）以及 4 列展开的实测反例；需补写预测与
  实测并排及偏差原因。
- **B2.3 取舍**：已有两个方案对比素材：
  1. 简单 16 元素循环 + scale 预解码/移位/32 位除法（采用）：P3 0.9729M
     cycles，Q&A 9.66M cycles，I-bus 1.12M bytes；
  2. 4 列循环展开（落选）：P3 降至 0.82M cycles，但代码膨胀使 I-bus
     升到 4.5M bytes，Q&A 反升至 11.75M cycles。
  已有速度/流量数据；落选方案面积/功耗需补测后再填完整表。

### B3 条件与正确性

- **B3.1 时序方程**：最终 A2 最差 setup 路径
  `data_mem_quad0.0.0.bank0/dout1[12] -> build_soc_coursesimsoc_dfi_p0_wrdata[12]`
  的 STA 数值为：launch 沿 `5.0000 ns + clock insertion 2.4111 ns = 7.4111 ns`，
  经宏 clk→dout 0.4349 ns 和四级单元延迟到 `arrival = 9.4716 ns`；
  required time 为 `10.0000 ns - 0.5000 ns output external delay = 9.5000 ns`，
  所以 setup slack `= 9.5000 - 9.4716 = +0.0284 ns`。最终签核 hold WNS 为
  `+0.1186 ns`，TNS 均为 0；建立/保持通用式子为
  `T_setup = T_capture_clock + T_period - T_launch_clock - T_data - T_uncertainty - T_setup_lib`
  及 `T_hold = T_launch_clock + T_data - T_capture_clock - T_uncertainty - T_hold_lib`。
  后续需把 hold 逐级数值同样列成表，并与 `eco3_sta_hold_paths.rpt` 核对。
- **B3.2 条件表**：1.8 V、25 °C、tt_025C_1v80、100 MHz、SAIF 活动窗口
  （p1/p2/p3 各 10 seeds + replay 记录）；最终新网表活动率待补。
- **B3.3 正确性论证**：golden `vectors.jsonl` 作为标准答案，逐位比较
  `output_bits`/状态/选 token；`cpu.jsonl` 比较字段包含
  `bit_mismatch_count=0`、`max_absolute_delta=0`、`status=PASS`。优化后
  12/12 NanoChat preflight 比较 token/hidden/logits 位级一致。

### B4 表达

- 一图一论点：待补图与图注（关键路径、P3 cycles 分解、面积/功耗代价）。
- 口径：硬件周期（mcycle CSR）与仿真耗时（墙钟秒）分开；RTL Verilator、
  Icarus SDF、OpenSTA 分别标明。
- 来源与未完成：`cpu/submission/evidence-index.md` 与
  `physical-cpu/a2/results/final-2026-12-16/README.md` 记录来源与缺口。

## 4. C 理解

### C.1 原理

三个算子按 SPEC：P1 为注意力/路由相关 INT8 算子，P2 为 split 注意力合并，
P3 为 MoE expert 计算；数值链路为 INT8 输入、INT32 点积、Q5.11 score、
Q22 requant / Q1.15 exp、BF16-RNE 输出。CPU 侧用 RV32IM 标量 C + MCU；
GPU 侧差异由另一工作区补充。详见 `design.md` 与 SPEC。

### C.2 瓶颈

基线 CPU P3 每 expert 对 16 个 intermediate 元素调用 Q5.11/Q10.22 转换，
两者都走 64 位软件除法 `__udivdi3/__umoddi3`；36 次 P3 调用累计 1.792M
cycles，成为 Q&A 最大热点。优化后 scale 每 expert 只解码一次，Q5.11 改
移位+RNE，Q10.22 先判定饱和再用 RV32M 32 位除法，P3 降到 0.973M cycles
（-45.71%），Q&A 11.861M→9.698M cycles（-18.23%）。预测与实测对照表待补。

### C.3 实验设计

已有单问题 baseline/optimized 对照和 12/12 冻结题回归，输入与时钟一致；
后续需补：
- 逐项关闭改动的消融（scale 预解码、移位 RNE、预饱和+32 位除法、内联
  LUT/BF16）；
- 固定输入/种子/时钟下的多方案对照；
- 排除 I-cache/布局与测量口径等替代解释，给出测量边界。

### C.4 反思与迁移

已有两个真实失败/偏差样本：
1. P3 4 列循环展开：局部算子 cycles 降低但代码体积/I-bus 倍增引起 I-cache
   抖动，端到端 Q&A 反而变慢；说明不能只看单算子 cycle。
2. A2 物理：placement 阶段估计裕量 +0.044 ns 与布线后 SPEF -2.32 ns
   巨大偏差，以及串行 buffer chain/天线修复对 hold 的影响表明，长宏引脚
   网、局部布线形态和天线二极管负载会显著改变时序；后续预测应基于抽取
   后的 RC 与真实宏引脚位置。

## 5. D CPU 优化实测

- **D.1 算子变快**：当前有单问题 P3 -45.71% 及 Q&A -18.23%；全量 CPU
  1000 题逐题周期与 3 算子几何平均待补跑，不把单题数据当成全量结果。
- **D.2 有效晋升**：最终 CPU A2 网表已满足 setup WNS +0.0284 ns ≥ 0、
  hold +0.1186 ns ≥ 0、DRC 0、antenna 0；但 RTL 与布线后网表的全量
  1000 题正确性+同条件提速至少 0.1% 仍待补跑；本报告不宣称 D2 已满足。
- **D.3 说清原因**：已有机制与计数器证据；逐项关闭改动的消融待补。
- **D.4 小模型变快**：交互单题 `根号5=？` 9,663,201 cycles（100 MHz 约
  96.63 ms），相对基线 one-shot 11,860,794 cycles 低约 18.5%，但同口径
  交互 baseline、首 token/每 token/整次会话三个时间及预先声明主指标待补。
- **D.5 代价报全**：已有指令数 -4.96%、I-bus -69.69%、D-bus -7.91%，
  P1 单题 cycles +3.77% 已如实记录；基线功耗见 `cpu_power_summary.json`；
  全量 1000 题变慢清单、面积/功耗/能耗最终新网表数据待补。
