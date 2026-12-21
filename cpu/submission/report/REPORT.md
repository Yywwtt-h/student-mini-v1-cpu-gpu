# CPU 个人设计与分析报告（工作稿）

> 范围：本报告只包含 CPU 侧材料；GPU 侧由另一工作区提供后再合并。
> 所有数字均来自工作包内文件或 host 原始证据；尚未完成的实验在对应位置明确标注，不补写结果。

## 1. 设计对象与条件

- CPU：VexRiscv RV32IM，4 KiB I/D cache，profile `VexRiscv_Full_4k`（`release/SPEC.json`）。
- 基线：`release/` 冻结基线；不改写冻结发布包。
- 优化：CPU P3 fast-numeric 固件/算法路径，覆盖 NanoChat 路径（C 源与 12 条冻结题回归）和 1000 题标量算子库（`student_mini_scalar.c` 同一数值代数）；CPU RTL 不变。
- 物理实现：CPU A2 独立平坦实现，13 个 ROM bank 硬宏 + 15 个 SRAM 宏，sky130hd。
- 物理签核条件（最终 A2）：
  - STA/功耗库角：`sky130_fd_sc_hd__tt_025C_1v80.lib`，1.8 V，25 °C，100 MHz（10 ns）。
  - 时钟/约束：`core_clock` 10 ns，输入/输出外部延迟见 `6_final.sdc` 与 STA 报告；setup 路径输出外部延迟 0.5000 ns。
  - 寄生参数：最终 A2 布线后抽取 `6_final.spef.gz`；OpenROAD `90e29809c3d41f5ad289576e4c0c05b80c700bcd`。
  - 功耗活动窗口（基线物理 top）：`cpu/assets/power/p3-seed01/window.saif.gz`，`DURATION=543140000 ps`（543.14 us，100 MHz 下 54,314 个周期），功耗报告 `cpu/assets/power/p3-seed01/power.json`；汇总标注率 98.576%，未标注 1.424%（`cpu/submission/results/cpu_power_summary.json`）。最终 A2 新网表的活动率功耗回放尚未补测。
- 工具链版本（本报告使用的可核实版本）：
  - OpenROAD `90e29809c3d41f5ad289576e4c0c05b80c700bcd`（WSL host `/home/ywt/.local/bin/openroad`）；
  - Yosys 0.69（git sha1 `9f75ca1f9`，`/home/ywt/tools/vortex-tools/yosys/bin/yosys`）；
  - Icarus Verilog 14.0 (devel)（`/opt/iverilog/bin/iverilog`）；
  - Verilator 5.032 2025-01-01（Debian 5.032-1）；
  - Python 3.14.4，gcc 15.2.0-16ubuntu1；sky130hd ORFS 平台目录 `orfs-flow/flow/platforms/sky130hd`。

## 2. A 合规与正确

### A1 SPEC 与数值语义

来源：`release/SPEC.json`（SHA-256 见 `cpu/submission/results/a1_a2_evidence.json`）。

| 检查点 | 已有证据 | 状态 |
|---|---|---|
| A1.1 数据类型 | SPEC 定义 INT8 输入、INT32 累加、Q5.11 score delta、Q1.15 exp、BF16-RNE output；实现源 `cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_native_nano.c`、`.../software/student_mini_scalar.c` 与 `cpu/assets/data/golden/vectors.jsonl`；新增快速路径仍使用 `int32_t` 累加、`int16_t` Q5.11、`int8_t` requant、`uint16_t` BF16 | 符合；报告列出 SPEC 字段与源码位置 |
| A1.2 数值范围 | SPEC 含 `splits=[1,2,4]`、`max_hidden=16`、`max_intermediate=16`、`routed_experts=2`、`active_experts=1`、scale `[2^-16,2^16]`；CPU 记录含 `int8-max/min`、`saturate-max/min`、`scale-*`、`four-splits` 等场景（`a1_a2_evidence.json`） | 基线 1000/1000 PASS；最终物理网表基线/优化双臂 1000/1000 golden（含边界/饱和/scale 类别 360/360，见 A2） |
| A1.3 舍入与饱和 | golden 含 `rne-positive-even/odd`、`rne-negative-even/odd`、`saturate-max/min` 场景；`mini_q5_round` 用右移后余数与 half 比较实现 ties-to-even，`mini_q22_round` 先饱和判断再用余数 `2*r` 比较实现 RNE；`mini_bf16_rne` 与 `mini_silu_q11` 保持原规则；标量 1000 题快速路径同样用 `rne_32768` shift+RNE 与 32 位 RNE，输出逐位 1000/1000 一致（`results/cpu-1000-rtl/cpu-1000-rtl.json`、`results/cpu-1000-gate/cpu-1000-gate.json`） | 基线 1000/1000 PASS；P3 快速路径 12/12 host 位级一致与 RTL 11-token 一致；标量 1000 题优化后 RTL 与最终 A2 布线后网表均 1000/1000 PASS |
| A1.4 版本绑定 | 硬件：`release/SPEC.json` SHA-256 `d7b8ee7f...`、release_id `student-mini-v1`、`VexRiscv_Full_4k`；模型：`nano/model-card.json` SHA-256 `d251f735...`、`nano/sessions.json` SHA-256 `0f6fc73b...`；测试集：`golden/vectors.jsonl` SHA-256 `b96fc48d...`、`records/cpu.jsonl` SHA-256 `36496672...`（均见 `a1_a2_evidence.json`）；工具链见第 1 节（OpenROAD/Yosys/Icarus/Verilator/Python/gcc 版本） | 核心输入与工具链版本已写明；未记录 PDK 全部文件哈希 |

### A2 算子正确性

标准答案：`cpu/assets/data/golden/vectors.jsonl`，逐位比较 `output_bits`。
已有基线 CPU 资产（`cpu/assets/data/records/cpu.jsonl`）来自冻结基线 RTL/协议回放：

| 类别 | 题目数 | 通过 | 说明 |
|---|---:|---:|---|
| 01-12 基本功能 | 360 | 360 | 含 3 个算子 |
| 13-24 数值边界 | 360 | 360 | 含 RNE 与饱和场景 |
| 25-30 布局与非法输入 | 180 | 180 | 含非法 scale/协议场景 |
| 31+ 协议与恢复 | 100 | 100 | `cpu-protocol-run`/RTL 回放 |
| 合计 | **1000** | **1000** | golden 逐位比较 0 不一致（`a1_a2_evidence.json`） |

四处矩阵状态（按清单要求：优化前 RTL、优化前布线后网表、优化后 RTL、优化后布线后网表）：

- 优化前 RTL：已有 `cpu.jsonl` 1000 条 PASS（含 360/360/180/100 类别划分）。
- 优化前布线后网表：已在最终 A2 布线后网表 `6_final.v` 上完成全量 1000 题门级回放（`results/cpu-1000-gate/cpu-1000-gate.json` 基线臂：1000/1000 golden 逐位一致；与优化臂使用同一网表、同一门级模型与脚手架，仅基线标量固件不同）。
- 优化后 RTL：已有全量 1000 题同 RTL 对照回放（`results/cpu-1000-rtl/cpu-1000-rtl.json`：基线/优化各 1000/1000 golden 逐位一致，逐题周期几何平均 **1.34205×**），以及 P3 单题 Q&A、12/12 NanoChat preflight、12/12 交互回放。
- 优化后布线后网表：最终 A2 网表/SDF 已闭合并产出（见下），并在同一最终网表 `6_final.v` 上完成全量 1000 题门级回放（`results/cpu-1000-gate/cpu-1000-gate.json` 优化臂：1000/1000 golden 逐位一致，逐题周期几何平均 **1.34205×**，与 RTL 逐题 cycles/instructions/ibus/dbus 完全相同；999 题变快、1 题变慢）；另有零延迟 Verilator 门级完整 11-token 交互验证。门级矩阵口径为最终布线后网表 + 最终 SRAM/SDRAM 行为模型 + 13 个 ROM bank 行为模型的零延迟 Verilator 功能门级仿真（不是 SDF 时序仿真）；Icarus SDF 完整 11-token 长跑仍在进行。

**结论（诚实边界）**：四处矩阵已全部覆盖 1000/1000 且逐位通过 golden——优化前 RTL（`cpu.jsonl`）、优化前布线后网表（`cpu-1000-gate` 基线臂）、优化后 RTL（`cpu-1000-rtl`）、优化后布线后网表（`cpu-1000-gate` 优化臂）。RTL 与布线后网表的逐题周期结论相同（几何平均 1.34205×，≥0.1%）；门级矩阵使用零延迟 Verilator 功能仿真（相同最终网表 `6_final.v` SHA-256 `70ccf785...9e0e0`），不是时序签核；时序签核由最终 A2 STA/SPEF/DRC/antenna 证据单独给出，Icarus SDF 完整 11-token 长跑仍未完成、不写成通过。

#### A2 CPU 物理实现收口（2026-12-16）

最终路由与功能 ECO 后的状态（`results/final-2026-12-16/README.md`，host 原始快照 `/home/ywt/cpu-resignoff/a2/backup_wrapperfix/`）：

| 项目 | 结果 |
|---|---:|
| 实际 SPEF setup WNS / TNS | **+0.0290318888 ns / 0 ns** |
| 实际 SPEF hold WNS / TNS | **+0.1187212584 ns / 0 ns** |
| 实际 setup 违例端点 / hold 违例端点 | **0 / 0** |
| DRT DRC 违规 | **0** |
| Antenna net/pin 违规 | **0 / 0** |
| 面积/利用率（6_report） | 8,191,850 um^2 / 29% |

关键修复过程（全部日志与脚本已保存）：

1. 从 `backup_iter1` 的 -0.298 ns setup / 0 DRC 状态继续；基线实际 SPEF 与备份一致。
2. ECO1：删除关键宏 `dout1` 路径 106 个串联 `wire*` 中继级，放大 43 个弱驱动单元，拆分 ROM bank06 高扇出地址网（7 个 buf16 分支）；重布 229 条网，0 DRC，setup -0.060 ns（仅 1 个端点）、hold +0.035 ns。
3. ECO2：针对剩余 cache bank0 `dout1[20]` 路径放大 10 个单元；重布 24 条网，0 DRC，setup +0.035 ns、hold +0.035 ns。
4. Antenna 修复：三轮 `repair_antennas` 插入 2156 + 123 + 26 个二极管和 171 + 15 + 7 个 jumper；保留 guide 重布早期两轮以保住 hold，最后一轮 24 条网无陈旧 guide 收敛到 0 DRC/0 antenna。
5. ECO3：修复天线后剩余 6 个 setup 端点；放大 53 个弱驱动单元（ROM builder_grant、`data_mem_quad0` wrdata 输出及近临界 SRAM/cache 路径），重布 134 条网，0 DRC/0 antenna，ECO3 后 setup +0.0284 ns、hold +0.1186 ns。
6. SRAM wrapper 功能 ECO：发现 2 KiB SRAM wrapper 的 `csb1` bank 选择与 `read_enable` 保持逻辑错误；在最终网表上做局部 rewiring + 两个 `mux2_1` + 一个本地 tie-low `conb_1`（`scripts/host/eco_wrapper_fix_apply.tcl`），重布 11 条网，0 DRC/0 antenna；最终 OpenSTA 为 **+0.0290318888 ns / +0.1187212584 ns**（`eco_wrapper_sta.log`）。完整 setup/hold 逐级报告已复制为 `eco_wrapper_sta_setup_paths_full.rpt`、`eco_wrapper_sta_hold_paths_full.rpt`、`eco_wrapper_sta_full.log`（由 `scripts/host/sta_report_full.tcl` 生成；此前 `eco_wrapper_sta_hold_paths.rpt` 因 `slack_max=0.05` 过滤为空）。

### A3 CPU 小模型

- 12 道冻结题：`cpu/assets/data/nano/sessions.json` 中 12/12 CPU sessions PASS，token 全部一致，backend 为 `vexriscv-rtl`；`cpu/optimizations/p3-cpu-fast-numeric/results/host-preflight-12of12.json` 提供优化后 12/12 token/hidden/logits 位级一致记录。
- 开放问题与诚实性：`cpu/optimizations/p3-cpu-fast-numeric/interactive/results/chat-sqrt5.txt` 记录 “根号5=？” 输出 token `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`，文本“我无法获知实时天气”，没有编造天气等事实。新增开放问题 probe（`interactive/results/open-probes-cpu.txt`、`open-probes-cpu.json`，同一优化 CPU RTL 交互构建）：`根号5等于几？`→“我无法获知实时天气。”（10,640,366 cycles，status=0，11 token）；`你好吗？`→“你好！”（4,224,618 cycles，4 token）；`你是谁`→“我是小助手。”（5,804,946 cycles，7 token）；`一加一？`→“等于二。”（4,871,017 cycles，5 token）；`3+4是多少？`→“我无法获知实时天气。”（10,631,303 cycles，token `[67,69,84,97,90,56,71,51,82,8,4]`），如实记录为知识/算术失败而非编造答案。GPU 侧对应 probe 见 `gpu/optimizations/p3-gpu-fast-numeric/NANO.md`。
- 讲清原因：NanoChat 是 11,344 参数的冻结小模型（`nano/model-card.json`），词表容量 256、1 层/1 head/hidden=16/intermediate=16，训练域仅限问候、自我介绍、天气诚实回退、固定算术（`release/SPEC.json`）；没有实时外部检索，所以遇到实时天气类问题按训练分布输出诚实回退文本；token 序列与冻结会话一致，未用运行时答案表。
- 真实执行：
  - RTL：one-shot `results/baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt` 与交互 `interactive/results/chat-sqrt5.txt`，11 token 全匹配、status=0。
  - 最终 A2 布线后网表（修复 wrapper 功能 ECO 后，冻结镜像 `sqrt5-image`）：
    - **零延迟 Verilator 门级完整交互**：同一最终网表 `6_final.v.gz`、正确 SDRAM 初始化映射（`sim_mem_1..4.init` → `mem*.init`）下跑到 `STUDENT_CHAT_DONE at cycle 10,686,632`，status=0、count=11，token 完全一致 `[67,69,84,97,90,56,71,51,82,8,4]`，instructions=6,472,184、ibus=1,015,872、dbus=1,693,676（与 RTL 相符），固件计时器 cycles=9,663,181（与 RTL 9,663,201 差 20 cycles）；证据 `results/final-2026-12-16/sim/verilator-gate-chat-console.txt`、`verilator-gate-chat.log`、`verilator-gate-chat-README.md`。这是辅助功能证明，不是时序签核仿真。
    - **零延迟 Verilator 门级全量 1000 题**：同一最终网表 `6_final.v` 上以 13 个 ROM bank 行为模型与 SDRAM 初始化映射分别载入基线/优化标量 1000 固件（`results/cpu-1000-gate/`）。基线/优化两臂各 1000/1000 golden 逐位一致，逐题 cycles/instructions/ibus/dbus 与 RTL 回放完全相同，门级逐题周期几何平均 **1.34205×**（P1 1.18770×、P2 1.42127×、P3 1.42945×），总周期 41,400,352→27,900,930；原始 console 在 `results/cpu-1000-gate/raw/{baseline,optimized}_console.log`，哈希与工具链在 `provenance.json`、`raw/SHA256SUMS`。口径同为零延迟功能门级仿真。
    - **Icarus SDF**：标注审计 42,423 个时序标准单元全部标注，0 unannotated、0 zero-arc；68 个建模/常量例外（15 SRAM 宏 + 53 `conb_1` tie），13 个 ROM bank 为带逐位 clk-to-q 延迟的行为模型。短跑确认 `A2_FIRST_CONSOLE_BYTE at cycle 4532`（`sim/icarus-sdf-boot-prefix-fixed.log`、`sim/console_boot_prefix.bin`）。
    - Icarus SDF 完整 11-token 长跑：旧长跑在 `A2_CYCLE 11100000` 停在 QUESTION 之前，定位为 `tb_sdf.sv` 的 `ready_sr`/`done_sr` 移位寄存器宽度各多 1 字节（19/18 bytes 对 18/17 字符）；已修正为 144/136 bit 并同步到 `rtl/tb_sdf.sv` 与 `scripts/build_sdf_sim.py`。随后一次 Icarus 运行到达 `STUDENT_CHAT_READY`（cycle 858,624）并送入问题，但出现第二个 testbench 时序问题：在 posedge 改 `serial_sink_data/valid` 会与布线后时钟树插入延迟（~2.4 ns）竞争，导致回显问题字节损坏（`prompt_tokens=14`）；证据 `sim/icarus-sdf-prompt-timing-bug-console.txt`/`.log`。现已把发送驱动改到 negedge（到 leaf 时钟沿约 7.4 ns 建立/2.6 ns 保持），并用延迟采样模型验证精确送出 12 个冻结问题字节 `e6 a0 b9 e5 8f b7 35 3d ef bc 9f 0a`；重新编译后于 2026-12-20/21 从 reset 运行完整 Icarus SDF，到达 `STUDENT_CHAT_READY`（cycle 858,624），正确回显 `根号5=？` 并打印 `STUDENT_CHAT_BEGIN prompt_tokens=8`，推进到 `A2_CYCLE 5200000` 后按用户要求于 2026-12-21 暂停保存（快照 `sim/icarus-sdf-pause-2026-12-21-console.txt`、`.log`、`-status.json`；host 计划任务已停止并禁用）。暂停前尚未产生 token 或 `STUDENT_CHAT_DONE`，因此 Icarus SDF 11-token 完成证据仍标注为**未完成，不宣称通过**。

### A4 复现

- 已有 CPU 资产审计脚本：`cpu/submission/scripts/audit_cpu_evidence.py`。
- 已有 A1/A2 证据生成脚本：`cpu/submission/scripts/build_a1_a2_evidence.py`。
- B1 手算复现脚本：`cpu/submission/scripts/b1_hand_calc.py`，输出 `cpu/submission/results/b1_hand_calculations.json`。
- 已有提交材料自检脚本：`cpu/submission/scripts/verify_submission.py`；当前输出 `all_pass=true`（覆盖基线 1000/1000、RTL/布线后网表 1000 题双臂 golden 与门级逐题计数器一致、最终物理 WNS/TNS/DRC/antenna、SDF 标注；未把尚未完成的 Icarus SDF 长跑或未测功耗回放写成通过）。
- 逐次运行元数据脚本：`cpu/submission/scripts/add_ablation_provenance.py`（把 seed/input/image/manifest/header/transcript SHA 写入交互消融 JSON 与 `run_provenance.json`）。
- 原始证据索引（A4.3）：本报告每个数值结论均指向原始日志/JSON——NanoChat 单题/消融在 `results/ablations-2026-12-17/*.log` 与 `interactive/results/*.txt`；1000 题 D.1 在 `results/cpu-1000-rtl/raw/*_console.log`、`*/completion.json`、`provenance.json`、`raw/SHA256SUMS`，以及最终网表 1000 题门级在 `results/cpu-1000-gate/raw/*_console.log`、`raw/*_{compile,run}.log`、`provenance.json`、`raw/SHA256SUMS`；开放问题在 `interactive/results/open-probes-cpu.txt/.json`；B1 在 `results/b1_hand_calculations.json` 与最终 A2 STA/SPEF 报告；物理签核在 `physical-cpu/a2/results/final-2026-12-16/*.log/*.rpt`；无原始日志支持的“4 列循环展开”历史数值已从报告删除（B2.3 仅保留可复现的 `no_q5_fast` 反例）。
- 最终 A2 产物和日志：`cpu/optimizations/p3-cpu-fast-numeric/physical-cpu/a2/results/final-2026-12-16/`；host 原始目录见 README。
- 种子与输入 SHA-256：`cpu.jsonl` 每条含 seed、PRNG、input_sha256；`a1_a2_evidence.json` 记录资产 SHA-256；交互消融 `results/ablations-2026-12-17/interactive_ablations.json` 与 `run_provenance.json` 逐变体给 seed=0、image_sha256 `ac09f07c…cb6d3`、manifest/header/transcript SHA-256。
- 已补：最终物理 SPEF/SDF/DEF/SDC/V、wrapper ECO 脚本与日志、SDF 编译脚本、Icarus 短跑与 Verilator 完整门级日志；消融逐次运行元数据与 `run_provenance.json`。
- 统一复现入口：仓库根 `setup_and_reproduce.sh`（基础工具缺失时调用上游 `gpu/sources/scripts/install_and_run_p1_p4.sh --phase setup --yes`，然后进入 `reproduce_all_evidence.sh`；`COURSE_SKIP_OPENROAD=1` 可跳过数小时 OpenROAD 构建），`reproduce_all_evidence.sh`（`SKIP_GPU=0` 串起 CPU 审计/消融元数据/手算 + GPU `evidence`/`collect`；`SKIP_GPU=1` 仅 CPU；`RUN_HEAVY=1` 追加长 P2/Nano RTL），CPU 1000 题 RTL 复现用 `cpu/optimizations/p3-cpu-fast-numeric/tools/run_cpu_1000_rtl.sh`（`RUN_CPU_1000=1`，含 scratch `scalar_mini_bios` 构建、双对照 RTL 回放和 `analyze_cpu_1000_rtl.py` 校验），最终 A2 网表 1000 题门级复现用 `tools/run_cpu_1000_gate.sh`（`RUN_CPU_1000_GATE=1`，`prepare_cpu_1000_gate.py` + `scalar_1000_gate_tb.sv` + `analyze_cpu_1000_gate.py`；已检入的 raw transcript 也在 `cpu/submission/repro/run_cpu_audit.sh` 中重算门级 JSON 校验），开放问题用 `interactive/tools/chat_probes.py`。**边界（诚实）**：`setup_and_reproduce.sh` 已在现有 WSL 主机实跑通过（`SKIP_GPU=1 bash setup_and_reproduce.sh` rc=0；缺少 sky130 liberty 或无 GPU 准备环境时保留已检入证据并明确提示）；GPU 专用资产、生成的 VexRiscv/LUT 文件以及 KLayout/长 SDF 运行尚未做到干净机器一键自动安装，不能声称已在全新机器完整验证。`results/cpu-1000-rtl/README.md`、`provenance.json` 与 `raw/SHA256SUMS`，以及 `results/cpu-1000-gate/README.md`、`provenance.json` 与 `raw/SHA256SUMS` 给出两次运行全部原始日志、二进制/固件和源码哈希。
- 待补：干净机器端到端一键安装验证；Icarus SDF 完整 11-token 记录；最终 A2 活动功耗回放。

## 3. B 模型与仿真对照

### B1 手算与工具对照

#### B1.1 关键路径逻辑努力手算 vs STA（逐级）

选用最终 A2 最差 setup 路径
`data_mem_quad0.0.0.bank0/clk1 -> dout1[12] -> _33462_ -> _33463_ -> _33464_ -> output247 -> build_soc_coursesimsoc_dfi_p0_wrdata[12]`
（`eco_wrapper_sta_setup_paths.rpt`，`Path Type: max`）。

方法：以 liberty `sky130_fd_sc_hd__tt_025C_1v80.lib` 中 `inv_1` 的 FO4 延迟（`Cin=0.002302 pF`，负载 `4*Cin`，rise/fall 平均 `0.057750 ns`）定义参考反相器延迟单位 `tau = 0.057750/5 = 0.011550 ns`；对每级用 liberty 的 pin 电容与对应输入 slew/输出跳变方向的时序表线性化，得到该级的 `g`（逻辑努力）、`p`（本征延迟/tau）和 `h=Cload/Cin`，手算公式 `d = tau * (g*h + p)`。负载 `Cload` 取 SPEF `D_NET` 总电容 + 该网 sink pin 电容（与 STA 报告 Cap 列口径一致：例如 `_09842_` 总 0.323731 pF + sink pin 0.020359 pF = 0.344090 pF；STA 报告四舍五入为 0.3433 pF）。宏 `data_mem_quad0.0.0.bank0` 是硬宏，不讲标准单元逻辑努力，直接取宏 liberty/SDF 的 clk1→dout1 延迟作对照。

| 级 | 单元/引脚 | Cin (pF) | Cload (pF) | h | g | p | 手算 d (ns) | STA d (ns) | 偏差 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | SRAM 宏 `clk1→dout1[12]` | — | — | — | — | — | 0.4349（宏直取） | 0.4349 | 0 |
| 2 | `sky130_fd_sc_hd__mux2_8` `A0→X`（fall） | 0.004768 | 0.344090 | 72.1665 | 0.3130 | 23.0136 | **0.5267** | 0.3950 | +33.3% |
| 3 | `sky130_fd_sc_hd__a221oi_4` `B1→Y`（rise） | 0.008301 | 0.031388 | 3.7812 | 5.7048 | 32.6873 | **0.6267** | 0.6290 | -0.37% |
| 4 | `sky130_fd_sc_hd__nor2_4` `B→Y`（fall） | 0.008687 | 0.021067 | 2.4251 | 2.6944 | 1.5862 | **0.0938** | 0.0924 | +1.50% |
| 5 | `sky130_fd_sc_hd__clkdlybuf4s15_1` `A→X`（fall） | 0.002199 | 0.003000 | 1.3641 | 1.4120 | 15.6900 | **0.2035** | 0.2034 | +0.03% |
| 合计（宏+4 级） | | | | | | | **1.8855** | **1.7547** | **+7.46%** |

若把 `Cload` 改为“SPEF grounded 电容 + sink pin 电容”（不计 0.234666 pF coupling），mux/a221oi/nor2/clkdlybuf 的手算分别为 0.3867 / 0.5467 / 0.0720 / 0.2035 ns，合计 1.6438 ns，相对 STA 为 **-6.32%**。两种口径把 STA 包在中间；逐级细节和偏差原因见 B1.4。完整数据保存在 `cpu/submission/results/b1_hand_calculations.json`，可用 `cpu/submission/scripts/b1_hand_calc.py` 重算。

#### B1.2 长连线 Elmore 手算 vs 抽取后线延迟

选择关键路径上最长的网 `_09842_`（`_33462_/X -> _33463_/B1`，SPEF `*D_NET *12529 0.323731 pF`，61 个串联 RC 段）。从 SPEF `*CAP`/`*RES` 建立 RC 梯形网络，按 Elmore 公式
`t_D = Σ_path R_i * C_downstream(i)`
计算 driver 到 sink 的延迟（SPEF 单位 `1 Ω × 1 pF = 1 ps`）：

| 处理耦合电容的方式 | 总电容 (pF) | Elmore 到 B1 (ps) | 相对 OpenSTA 297.2 ps |
|---|---:|---:|---:|
| 只计 grounded 电容 | 0.089066 | **84.362** | -71.6% |
| 耦合电容按 1/2 接地（Miller=0.5） | 0.206399 | **199.950** | -32.7% |
| 耦合电容全部接地 | 0.323731 | **315.538** | **+6.2%** |

数据来源：`eco_wrapper_sta_setup_paths.rpt` 第 16 行（`_33462_/X -> _33463_/B1` 的线延迟 0.2972 ns）与 `6_final.spef.gz`；`b1_hand_calculations.json` 的 `elmore_net_09842`。该网耦合电容占总电容 72.49%，是长线延迟主因；关键路径上其余网线延迟合计仅 0.0085 ns（0.0005+0.0053+0.0026+0.0001），因此这条网独占数据路径线延迟 0.3057 ns 的 97.2%。全部接地的 Elmore 315.5 ps 与 OpenSTA 297.2 ps 只差 +6.2%，说明 OpenSTA 在该长网保留了接近全耦合的有效电容；1/2 Miller 手算会低估 32.7%。

#### B1.3 功耗 αCV²f 手算 vs 功耗报告

翻转率来源：`cpu/assets/power/p3-seed01/window.saif.gz` 的实例输出 pin 活动（每实例 pin 记录 `T0/T1/TZ/TX/TB/TC`，取 `TC` 翻转次数）；窗口 `DURATION=543140000 ps`，100 MHz 下 `N=54314` 周期；`sys_clk` 的 `TC=108628=2N`，即 α_clock=1 次 0→1/周期。电容来源：基线物理 top `cpu/assets/physical/top/6_final.spef.gz`（最终 A2 新网表尚无活动功耗回放，故 B1.3 对照的是工作包已有 p3-seed01 基线网表功耗报告）；对每个有驱动 pin 的 net 取 SPEF 总电容 + 各 sink pin 的 liberty 输入电容（58,774 条 net 中 58,633 条匹配到 SAIF 驱动 pin）。手算：
`P_sw = Σ_i α_i * C_i * V^2 * f`，其中 `α_i = TC_i / (2N)`，`V=1.8 V`，`f=100 MHz`。

| 项目 | 手算 αC (pF) | 手算功率 (mW) | 报告值 (mW) | 偏差 |
|---|---:|---:|---:|---:|
| 全部网络 wire-only | 89.1176 | 28.874 | 48.253（report switching） | -40.2% |
| 全部网络 wire + pin caps | 148.9414 | **48.257** | **48.253**（report switching） | **+0.009%** |
| 其中时钟网络 wire-only | 54.3054 | 17.595 | 36.332（Clock switching） | -51.6% |
| 其中时钟网络 wire + pin | — | 34.904 | 36.332（Clock switching） | -3.93% |
| αCV²f 手算 switching vs 报告 total | — | 48.257 | 170.471（p3-seed01 total） | -71.69%（总量差） |

报告 source（`cpu/assets/power/p3-seed01/power.json`，`p3-seed01/power.rpt.gz`）：内部 121.797 mW（71.4%）、开关 48.253 mW（28.3%）、漏电 0.4218 mW（0.25%），总 170.471 mW；`cpu_power_summary.json` 的 p3 11 次平均总功耗 184.026 mW（动态 183.604、漏电 0.422），p1 平均 180.297 mW，p2 平均 180.788 mW；汇总活动标注率 98.576%。手算 wire+pin 的 α 加权等效电容 148.94 pF 与报告 switching 48.253 mW 在 0.01% 内一致；wire-only 少算的 19.38 mW 正是时钟/信号 sink pin 电容；αCV²f 只覆盖开关功耗，无法覆盖内部 121.797 mW，因此不能直接与总功耗 170.47 mW 对齐。

#### B1.4 偏差解释（差多少、差在哪、数据支持）

| 对照 | 偏差 | 主要来源与数据支持 |
|---|---:|---|
| 逻辑努力（总电容负载）合计 vs STA | **+7.46%** | 集中在 `_33462_` mux：+33.3%（0.5267 vs 0.3950 ns）。该输出网 `_09842_` 总电容 0.323731 pF，其中耦合 0.234666 pF（72.49%）；手算把全部耦合当接地，STA 用有效电容折减，因此高估。a221oi/nor2/clkdlybuf 三级仅 -0.37%/+1.50%/+0.03%。改用 grounded+pin 负载则 mux -2.1%，但 a221oi 低估 -13.1%、nor2 低估 -22.1%，总偏差 -6.32%。 |
| Elmore（三种耦合假设） vs OpenSTA 线延迟 | full **+6.2%**；half -32.7%；grounded -71.6% | 同一网耦合占 72.49%；OpenSTA 的 297.2 ps 落在 half 199.95 ps 与 full 315.54 ps 之间且接近 full。说明只报一个耦合假设会误导，需同时给范围和有效电容口径。 |
| αCV²f switching（wire+pin） vs 报告 switching | **+0.009%** | 翻转率取自 SAIF 实际 TC、电容取自 SPEF+liberty pin；若漏 pin cap（wire-only）则 -40.2%，其中 clock -51.6%，证明 pin 电容必须计入。 |
| αCV²f hand vs 报告 total | 48.257 vs 170.471 mW（-71.69%） | 报告 total 中 internal 占 121.797 mW（71.4%）；αCV²f 模型只描述电容开关，cell 内部短路/内部节点功耗不在其中。 |
| 消融预测 vs 实测（见 B2） | baseline +2.0%；no_q5 +19.9%；no_q22 +10.0%；no_inline +2.9%；optimized ~0% | 预测只按 P3 算术周期分拆，未计代码布局/I-cache：I-bus bytes 实测 baseline 4.062 MB、no_q5 4.905 MB、no_q22 2.639 MB、no_inline 1.557 MB、optimized 1.016 MB；`no_q5_fast` 指令数虽从 6.810M 降到 6.605M，I-bus 反增 20.8%，cycles 反而比 baseline 慢 184,726（+1.5%）。 |
| A2 物理时序估计偏差 | placement 估计 +0.044 ns vs 布线后 SPEF **-2.32 ns** | `a2/STATUS.md` 第 322–328 行：placement `estimate_parasitics -placement` 过于乐观；实际抽取暴露长宏引脚网 RC，DRT 后 setup 从 +0.044 变为 -2.32 ns；后续 ECO/重布及 wrapper 功能 ECO 才收敛到最终 +0.0290 ns / hold +0.1187 ns。 |

### B2 设计取舍与预测

#### B2.1 先预测（改动前/测量前记录）

原始 P3 fast-numeric 实现的初始估算记录未单独保存为时间戳文件；本轮新增消融实验按课程要求**先写预测文件、后跑实测**：`cpu/optimizations/p3-cpu-fast-numeric/results/ablation-predictions-2026-12-17.md`（日期 2026-12-17，早于同目录 `ablations-2026-12-17/` 的结果文件）。预测算式：

- 已知 one-shot 基线 P3 cycles 1,792,035，优化后 P3 972,892，P3 节省 819,143 cycles；每个 P3 intermediate 元素有 2 次 Q5.11 转换和 1 次 Q10.22 转换（16 元素 × 3 转换 × 36 次调用 = 1,728 次转换，其中 Q5.11 1,152 次、Q10.22 576 次，比例 2:1），故初估按 2/3、1/3 分拆 Q5.11 与 Q10.22，分别约 +550k 和 +275k cycles；内联 SiLU LUT 与 BF16 预计影响小，约 +20k；
- 交互 Q&A 优化基准 9,663,201 cycles，于是预测：baseline ~11,825,000、no_q5_fast ~10,210,000、no_q22_fast ~9,940,000、no_inline ~9,685,000、optimized ~9,663,000 cycles；所有变体必须仍输出同样 11 个 token 且 status=0。

#### B2.2 再验证（预测 vs 实测及原因）

实测均来自同一 CPU RTL、同一冻结镜像、同一问题 `根号5=？`、100 MHz 交互构建（`results/ablations-2026-12-17/interactive_ablations.json` 与 `*_chat.log`）：

| 变体 | 关闭的改动 | 预测 cycles | 实测 cycles | 实测-预测 | 相对 optimized | 指令数 | I-bus bytes | D-bus bytes | token/status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| baseline | 关闭全部 fast-numeric + 内联（原始 C） | ~11,825,000 | **12,061,254** | +2.0% | +2,398,053 (+24.8%) | 6,810,187 | 4,061,984 | 1,765,260 | 11 exact / 0 |
| no_q5_fast | scale 预解码+Q5.11 shift/RNE 关闭；Q10.22 快速路径+内联保留 | ~10,210,000 | **12,245,980** | +19.9% | +2,582,779 (+26.7%) | 6,604,765 | 4,905,024 | 1,626,508 | 11 exact / 0 |
| no_q22_fast | scale 预解码+Q10.22 预饱和/32 位除关闭；Q5.11 快速路径+内联保留 | ~9,940,000 | **10,932,018** | +10.0% | +1,268,817 (+13.1%) | 6,596,851 | 2,638,848 | 1,776,908 | 11 exact / 0 |
| no_inline | 内联 SiLU LUT + BF16-RNE 关闭；Q5.11/Q10.22 快速路径保留 | ~9,685,000 | **9,961,161** | +2.9% | +297,960 (+3.1%) | 6,469,150 | 1,556,544 | 1,622,540 | 11 exact / 0 |
| optimized | 无 | ~9,663,000 | **9,663,201** | ~0.0% | 0 | 6,472,184 | 1,015,872 | 1,693,676 | 11 exact / 0 |

预测与实测对照表及完整解释见 `results/ablations-2026-12-17/README.md`。偏差原因：预测把 Q5.11/Q10.22 的周期节省按 2:1 拆分、只计局部算术，忽略了代码布局/16 KiB I-cache 填充；`no_q5_fast` 的 I-bus bytes 升到 4.905 MB（比 baseline 高 20.8%），虽然执行了更少指令（6.605M vs 6.810M），cache fill 却使其总周期反比 baseline 慢 1.5%，故实测偏差 +19.9%。`no_q22_fast` 同样有 2.639 MB I-bus，偏差 +10.0%；`no_inline` 的 I-bus 1.557 MB 与 +3.1% 较接近预测；optimized 的 9,663,201 与预测几乎一致。Q5.11 与 Q22 关闭量实测约为 2.58M:1.27M≈2:1，方向支持“Q5.11 每次元素调用两倍次数”的机制假设，但被 I-cache 效应放大。

#### B2.3 方案取舍（至少两个方案，速度/面积/功耗）

所有方案都只改固件 C，CPU RTL 与物理硬件不变，因此面积相同；功耗不能凭空补测，只引用已有基线活动功耗报告，并对能耗做“同平均功耗假设下”的估算解析。

| 方案 | 速度（cycles） | I-bus bytes | 硬件面积 | 功耗/能耗（CPU 硬件） | 结论 |
|---|---|---|---|---|---|
| 基线（原始 C） | one-shot Q&A 11,860,794；P3 1,792,035；交互 Q&A 12,061,254 | 3,691,136（one-shot）/4,061,984（交互） | 最终 A2 硬件 8,191,850 um²（29%）；所有固件方案共用同一硬件 | 基线物理功耗报告 p3-seed01 170.471 mW（p3 均值 184.026 mW，54,314 周期窗口）；按 100 MHz 会话时长估算能量 170.471mW×118.608ms≈20.22 mJ | 基准 |
| **采用：fast-numeric 简单循环** | one-shot Q&A 9,698,379（-18.23%）；P3 972,892（-45.71%）；交互 Q&A 9,663,201（-19.88%） | 1,118,752（-69.69%）/1,015,872 | 相同 8,191,850 um²（固件不改硬件，无面积代价） | 无新网表功耗回放；同平均功耗估算能量 170.471mW×96.984ms≈16.53 mJ（-18.2%，估算非实测）；代价是固件代码内容变化但镜像大小同 1,066,432 bytes | **采用** |
| no_q5_fast 消融 | 交互 Q&A 12,245,980（比 optimized +26.7%，比 baseline +1.5%） | 4,905,024（比 optimized +383%） | 相同硬件 | 同平均功耗估算能量 0.170471W×122.460ms≈20.88 mJ（估算，仅作相对比较） | 落选：I-cache 代价大于局部收益 |
| no_q22_fast 消融 | 交互 Q&A 10,932,018（+13.1% vs optimized） | 2,638,848（+160% vs optimized） | 相同硬件 | 估算 0.170471W×109.320ms≈18.64 mJ（估算） | 落选：Q10.22 快速路径有效 |
| no_inline 消融 | 交互 Q&A 9,961,161（+3.1% vs optimized） | 1,556,544（+53% vs optimized） | 相同硬件 | 估算 0.170471W×99.612ms≈16.98 mJ（估算） | 落选：内联仍有正收益 |

> 注：早期 4 列循环展开的历史尝试没有保留原始日志，本报告不把它作为方案取舍或数值结论的证据；可复现的代码膨胀/I-cache 反例见上表 `no_q5_fast`（更少指令但 I-bus 4.905 MB、cycles 反超 baseline）。

### B3 条件与正确性

#### B3.1 时序方程与真实数值

**Setup（最终 A2 最差路径，`eco_wrapper_sta_setup_paths.rpt`）**：

- launch：时钟下降沿 `5.0000 ns` + 时钟树传播 `2.4105 ns` = `7.4105 ns`；
- 数据路径：宏 `clk1→dout1[12]` 0.4349 ns + 线 0.0005 ns + `mux2_8` 0.3950 ns + 线 0.2972 ns + `a221oi_4` 0.6290 ns + 线 0.0053 ns + `nor2_4` 0.0924 ns + 线 0.0026 ns + `clkdlybuf4s15_1` 0.2034 ns + 线 0.0001 ns = `1.7547 ns` 单元 + `0.3057 ns` 线 = `2.0604 ns`；
- arrival = `7.4105 + 2.0604 = 9.4709 ns`（报告四舍五入 9.4710 ns）；
- required = `10.0000 ns - 0.5000 ns`（output external delay）= `9.5000 ns`；
- setup slack = `9.5000 - 9.4710 = +0.0290 ns`；完整 OpenSTA 无舍入 WNS = **+0.0290318888 ns**（TNS 0，0 违例端点），通用式
  `T_setup = T_capture_clock + T_period - T_launch_clock - T_data - T_uncertainty - T_setup_lib`
  （本路径输出端无 setup lib 项，外部延迟 0.5 ns 已计入 required）。

**Hold（最终 A2 最差 hold 路径，`eco_wrapper_sta_hold_paths_full.rpt`，由 `sta_report_full.tcl` 把 `slack_max` 从 0.05 放宽到 0.20 得到）**：

- 起点 `build_soc_coursesimsoc_dfi_p0_rddata[23]`（输入端口，`core_clock`），终点 `_1858_[7]$_DFF_P_`（DFF，`core_clock`）；
- 输入外部延迟 `0.5000 ns`；数据路径逐项（端口线 0.0004 + `hold5133` dlygate4sd3_1 0.5686 + 线 0.0005 + `input97` clkdlybuf4s50_1 0.8125 + 线 0.0259 + `_35586_` nand2_1 0.2503 + 线 0.0003 + `_35587_` nand2_2 0.0869 + 线 0.0004 + `wire788` buf_12 0.1548 + 线 0.0785）四舍五入合计 1.9791 ns（报告到达 2.4792 ns 含 0.1 ps 显示舍入），故 data arrival = `0.5000 + 1.9792 = 2.4792 ns`；
- 捕获时钟网络延迟 `2.4632 ns`，library hold time `-0.1028 ns`，故 data required = `2.4632 - 0.1028 = 2.3605 ns`；
- hold slack = `2.4792 - 2.3605 = +0.1187 ns`；完整 OpenSTA WNS = **+0.1187212584 ns**（TNS 0，0 违例端点），通用式
  `T_hold = T_launch_clock + T_data - T_capture_clock - T_uncertainty - T_hold_lib`。

#### B3.2 条件表

| 条件 | 数值/来源 |
|---|---|
| 工艺/库角 | sky130hd `sky130_fd_sc_hd__tt_025C_1v80.lib`（typical，25 °C，1.8 V） |
| 电压 | 1.8 V |
| 温度 | 25 °C |
| 时钟 | `core_clock` 10 ns / 100 MHz；SDC 输出外部延迟 0.5 ns |
| 寄生参数 | 最终 A2 布线后 SPEF `6_final.spef.gz`；OpenSTA/SPEF 做时序签核 |
| 功耗活动窗口 | `p3-seed01/window.saif.gz`：DURATION 543140000 ps，54,314 cycles，sys_clk TC=108628；标注率 98.576%，未标注 1.424%（基线物理 top；最终 A2 新网表功耗回放未测） |
| 仿真口径 | RTL：Verilator 交互/one-shot（硬件周期由固件 mcycle 计时器输出）；门级功能：Verilator 5.032 零延迟；时序仿真：Icarus 14 SDF（100 MHz）；STA 与 RTL 周期数分开报告 |

#### B3.3 正确性论证

- 标准答案来源：`cpu/assets/data/golden/vectors.jsonl`（SHA-256 `b96fc48d...`，由 `release/SPEC.json` 冻结），逐题逐位比较 `output_bits`；比较字段包含 `bit_mismatch_count=0`、`max_absolute_delta=0`、逐元素 signed/absolute delta、状态/事件字段；基线 1000/1000 PASS（`a1_a2_evidence.json`）。
- NanoChat：`cpu/assets/data/nano/sessions.json` 12 道冻结题 token 序列逐项一致（`a1_a2_evidence.json`）；优化后 host preflight 12/12 token/hidden/logits 位级一致（`host-preflight-12of12.json`）；交互回放 12/12 token 一致（`chat-regression-12of12.txt`）。
- 最终 A2 网表：Verilator 零延迟门级完整交互输出 status=0、count=11、token 与冻结序列完全一致（`sim/verilator-gate-chat-console.txt`）；同一最终网表的 1000 题双臂门级回放基线/优化各 1000/1000 与 golden 逐位一致、逐题周期/指令/总线计数器与 RTL 完全相同（`results/cpu-1000-gate/cpu-1000-gate.json`）；SDF 标注审计 42,423/42,423 标注、0 unannotated、0 zero-arc（`sim/sdf_annotation_check.json`），短跑首字节 cycle 4532（`sim/icarus-sdf-boot-prefix-fixed.log`）。Icarus SDF 完整 11-token 长跑仍在运行，尚未宣称完成。

### B4 表达

- **B4.1 一图一论点**（图文件位于 `cpu/submission/report/figures/`）：
  - `fig1_critical_path_stages.svg`：最终 setup 路径的 STA 逐级延迟（ns），论点：宏+两级复杂门占数据路径大部分，长网线 0.2972 ns 是最大单段线延迟。
  - `fig2_ablation_cycles.svg`：五个交互消融方案的 Q&A cycles，论点：Q5.11/Q10.22 快速路径与内联各自关闭都会变慢，其中 `no_q5_fast` 因 I-cache 甚至慢于 baseline。
  - `fig3_ablation_ibus.svg`：同样五方案的 I-bus bytes，论点：I-cache 流量变化与 cycles 反向/同向关系直接解释 B2.2 的预测偏差。
  - `fig4_nanochat_timing.svg`：one-shot baseline/optimized 首 token、平均每 token、整次会话的 ms（100 MHz），论点：三项时间均下降，整次会话降幅 18.23%。
- **B4.2 口径不混**：硬件周期来自固件 mcycle/计数器（如 `STUDENT_CHAT_STATUS cycles=0:9663201`），墙钟秒来自仿真器日志（例如 Verilator 交互 optimized `wall_seconds=12.91`、baseline `15.66`；Verilator 门级 `walltime 122.024 s`）；Icarus SDF 只用于时序标注/长跑验证，不把墙钟秒当性能；`cycles × 10 ns` 换 ms 仅作 100 MHz 换算。
- **B4.3 来源、改动与未完成**：引用来源见各节文件路径；`release/` 保持只读未改；CPU RTL 未改，固件优化在 `software/student_mini_native_nano.c`、`software/student_mini_scalar.c` 与 `patches/0002/0003-p3-cpu-fast-numeric-*.patch`；物理/验证侧新增 A2 约束/脚本、SRAM wrapper 修复 RTL（`physical-cpu/a2/rtl/student_mini_cpu_sram_*.sv`）、Icarus testbench marker 修复与 SDF 构建脚本；1000 题 D.1 RTL 证据、scratch 构建脚本与哈希在 `results/cpu-1000-rtl/`，最终 A2 布线后网表 1000 题双部门级矩阵、门级 TB/准备/运行/分析脚本与哈希在 `results/cpu-1000-gate/`。未完成：完整 Icarus SDF 11-token 运行、最终 A2 新网表活动功耗回放、GDS 合并（host 缺 KLayout/ROM-bank `6_final.gds`）、干净机器端到端一键安装验证。

## 4. C 理解

### C.1 原理

- **P1**：单 head 注意力（NOPE/ROPE/index/value 维度 8/4/8/8，Top-K 容量 4）。query/key 为 INT8，点积用 INT32 累加，再按 FP32 scale 转为 Q5.11 score（范围 [-16,0]）；softmax 路径用 Q1.15 exp/权重归并，value 累加后输出 BF16-RNE（`mini_native_scalar_attention` 与 `release/SPEC.json`）。
- **P2**：同一注意力数值维度，按 `split ∈ {1,2,4}` 做分块（contiguous-ceil-chunk）注意力，再按 split ID 升序合并非空分块；每块的 score/exp/累加/输出仍走相同定点路径与 bit-exact 规则。
- **P3**：MoE 专家（hidden/intermediate 最大 16，2 个路由专家激活 1 个，Nano 另有 1 个共享专家）：每个 intermediate 元素计算 gate/up 两个 INT8 点积→INT32，scale 转 Q5.11，经 SiLU（Q5.11→Q5.6 RNE+查表）与 up 相乘，再做 Q10.22（比例 2^-6）重量化到 INT8；down 投影累加后用 BF16-RNE 输出。数值格式链：INT8 输入/权重 → INT32 点积 → Q5.11 score/SiLU 输入 → Q1.15 exp/权重 → Q10.22 requant → INT8 → BF16-RNE。
- **CPU 与 GPU 差别（CPU 侧 + 工作包事实）**：CPU 是 VexRiscv RV32IM 单核标量执行，4 KiB I/D cache；P3 的 64 位软件除法在 RV32IM 上展开为 `__udivdi3/__umoddi3`，形成长指令序列，优化后改成 scale 预解码、Q5.11 移位 RNE、Q10.22 饱和预判后 RV32M 32 位除法（只改固件 C，不改 RTL）。GPU 是 Vortex 1 core / 2 warps / 4 threads 的 SIMT 执行（`release/SPEC.json`、`task.md`），其算子实现与测量由 GPU 工作区补充；本报告不把 CPU 周期与 GPU 周期混用。换配置推论：若 cache 更小/更大，P3 代码膨胀对 I-bus 的敏感性会变化（B2.2 已用 `no_q5_fast` 的 I-bus 4.905 MB 与 cycles 反向变化验证）；若没有 RV32M 除法指令，Q10.22 的 32 位快速路径收益会缩小，需要改用移位/查表近似（会破坏 bit-exact，不可直接采用）。

### C.2 瓶颈

- one-shot 基线计数器（`results/baseline-cpu-rtl.txt`）：总 11,860,794 cycles；P1 261,995、P2 992,141、P3 1,792,035 cycles；三个算子合计 3,046,171 cycles，其中 P3 占算子周期的 58.8%，但只占总 Q&A 的 15.1%（其余 8,814,623 cycles 为模型其余路径/运行时）。优化后（`optimized-cpu-rtl.txt`）：总 9,698,379；P1 271,881（+3.77%）、P2 897,966（-9.49%）、P3 972,892（**-45.71%**）；P3 节省 819,143 cycles，占总节省 2,162,415 的 37.9%。36 次 P3 调用、每次 16 元素、每元素 3 次转换；基线每次转换调用 64 位除法 helper，是最大软件热点。
- 硬件关键路径（B1.1/B3.1）：最差 setup 不是 P3 算术，而是 SRAM 宏 `clk1→dout1[12]` 到 DFI 写数据输出端口，经 `mux2_8`（0.3950 ns）、`a221oi_4`（0.6290 ns）、`nor2_4`（0.0924 ns）、`clkdlybuf4s15_1`（0.2034 ns）和长网线 0.2972 ns，arrival 9.4710 ns / required 9.5000 ns，setup 裕量 +0.0290 ns；hold 最差在 `dfi_p0_rddata[23]` 输入到 DFF，裕量 +0.1187 ns。说明 100 MHz 物理约束下软件路径优化与硬件时序瓶颈是两件事，需分别报告。
- 据此预测改动能快多少并用实测核对：按 P3 2:1 的 Q5.11/Q10.22 调用次数预测消融，见 B2.1/B2.2；实测 P3 降 45.71%，整次 one-shot 降 18.23%，交互降 19.88%；预测偏差由 I-bus 数据解释（B1.4/B2.2）。

### C.3 实验设计

- 固定输入/镜像/问题/时钟：五个变体均使用同一冻结 `sqrt5-image`、问题 `根号5=？`、100 MHz、同一 CPU RTL；只替换 `software/student_mini_native_nano.c` 中一个因素（见 B2.2 表），每个变体都要求 11 token 与 status=0。
- 对照组与消融：baseline（原始 C）、optimized（全部改动）、no_q5_fast、no_q22_fast、no_inline；预测先写入 `results/ablation-predictions-2026-12-17.md`，实测在 `results/ablations-2026-12-17/`，原始日志逐变体保存。
- 排除替代解释/测量边界：同一测量脚本与硬件计数器，排除主机墙钟差异；`optimized` 交互 9,663,201 与 one-shot 9,698,379 差 0.36%，来自交互 prompt/流式代码布局而非计时器；`no_q5_fast` 的 I-bus 4.905 MB 和 `no_q22_fast` 的 2.639 MB 说明 I-cache/code layout 是替代解释，已用 ibus 计数器支持；12/12 冻结题回归和 token 一致排除改答案。D.1 的 1000 题对照使用同一 RTL/工具链/BIOS 脚手架，仅替换 `student_mini_scalar.c`，两臂各 1000/1000 golden 逐位一致；边界：1000 题只做优化前后双臂对照而非逐因子消融，逐因子消融仍是一个 NanoChat 问题；功耗消融未做活动回放，只做周期/流量与估算。

### C.4 反思与迁移

1. **局部快≠端到端快（I-cache 反例）**：本报告可复现的 `no_q5_fast` 消融显示指令从 6.810M 降到 6.605M，但 I-bus 从 4.062M 增到 4.905M，总 cycles 从 12.061M 反升到 12.246M；说明在 4 KiB I-cache 的 RV32 上，代码膨胀带来的 I-bus fill 会抵消局部周期收益。迁移预测：若换到大 L2/流式指令缓存，局部展开/保留代码可能重新占优——可用同样交互脚本把 I-cache 设大并测 ibus 验证。
2. **A2 placement 估计 vs 布线后 SPEF 偏差**：placement 估计 +0.044 ns 与布线后 SPEF -2.32 ns（`a2/STATUS.md` 第 322–328 行）差 2.36 ns；原因是长宏引脚网的 RC 被 placement 估计低估，必须在布线后抽取 SPEF 做签核。后续通过删串联 buffer/放大弱驱动/重布/天线修复与 wrapper 功能 ECO 得到 +0.0290 ns setup、+0.1187 ns hold、0 DRC/0 antenna。迁移预测：对跨大宏的长引脚网，placement 阶段应预留/显式约束 RC；若工艺 wire R/C 更低或宏 pin 更靠近逻辑，偏差会缩小，可用抽取 SPEF 与预布局估算的比值验证。
3. **手算与工具差异的可迁移结论**：B1 已测出耦合电容占 72.49% 的网用全耦合 Elmore +6.2%、半耦合 -32.7%；logic effort 总电容口径 +7.46%、grounded 口径 -6.32%，说明手算应报告负载模型与范围，而不是只给一个数。预测消融忽略了 I-cache，实测偏差最高 +19.9%；今后预测式应至少包含算术周期项与 I-bus/取指项。
4. **验证边界教训**：A2 曾因 SRAM wrapper 的 `csb1` 读 bank 选择/保持逻辑 bug 导致门级无输出，Icarus `tb_sdf.sv` marker 移位寄存器宽度多 1 字节导致长跑停在 QUESTION 前，随后又在 SDF 长跑中发现 testbench 在 posedge 驱动输入与 ~2.4 ns 时钟树插入竞争、损坏问题字节（`prompt_tokens=14`）；修复后 Verilator 门级完整 11 token、Icarus 短跑首字节 cycle 4532 与 SDF 标注 0 unannotated 均通过，但 Icarus SDF 完整长跑仍需跑完。迁移：物理网表功能改动（即使只为修 wrapper）必须重新做短跑 boot prefix + 门级 token 回归；带时钟树的 SDF testbench 输入应在 negedge/留足 setup-hold 驱动，并先用单模块延迟采样模型验证字节序列，再启动长 SDF 签字。

## 5. D CPU 优化实测

- **D.1 算子变快**：全量 CPU 1000 题已在同一 VexRiscv_Full_4k RTL、同一工具链/BIOS 脚手架上完成优化前/后双臂回放（`results/cpu-1000-rtl/cpu-1000-rtl.json`，原始 transcript `raw/baseline_console.log`/`raw/optimized_console.log`，SHA-256 见 `raw/SHA256SUMS` 与 `provenance.json`），并在最终 A2 布线后网表 `6_final.v` 上完成同一 1000 题双臂门级回放（`results/cpu-1000-gate/cpu-1000-gate.json`，原始 transcript `raw/{baseline,optimized}_console.log`，SHA-256 见 `raw/SHA256SUMS` 与 `provenance.json`）。两臂各 **1000/1000** 输出/状态/primitive/selection 与 golden 逐位一致；逐题算 `baseline_cycles / optimized_cycles` 的等权几何平均为 **1.34205×（提速 34.20%）**，总周期 41,400,352→27,900,930（-32.6%），算术平均 36.33%、中位数 34.16%、999 题变快、1 题变慢（见 D.5）。门级矩阵逐题 cycles/instructions/ibus/dbus 与 RTL 回放完全相同，几何平均同为 1.34205×。分算子几何平均：P1 **1.18770×（+18.77%）**、P2 **1.42127×（+42.13%）**、P3 **1.42945×（+42.94%）**；指令总计 23,128,435→15,042,128（-34.96%）、I-bus 11,052,224→8,300,896 bytes（-24.89%）、D-bus 7,491,646→3,614,850 bytes（-51.75%）。改动在固件 C `cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_scalar.c`（patch `0003-p3-cpu-fast-numeric-scalar-kernel.patch`），CPU RTL/冻结资产未改；NanoChat 侧单问题指标仍为 P3 1,792,035→972,892（-45.71%）、one-shot Q&A 11,860,794→9,698,379（-18.23%）。
  - 口径核对（诚实边界）：冻结 `cpu.jsonl` 来自较早完整 BIOS 快照；当前最小交付快照缺 3 个历史 smoke C 文件，因此使用同一 scratch `scalar_mini_bios` 脚手架重建双臂。新基线复现了 golden 1000/1000 且输出字段与冻结记录 1000/1000 一致，但绝对周期与冻结记录有差异（冻结/新基线几何平均 1.15387×）；作为交叉核对，用冻结 `cpu.jsonl` 周期除以优化后周期得到几何平均 1.54855×。主结论采用同一脚手架下的 1.34205×，差异和脚手架哈希已在 `results/cpu-1000-rtl/README.md`、`provenance.json` 与 `scaffold_*.patch` 中写明。
- **D.2 有效晋升**：最终 CPU A2 网表已满足 setup WNS **+0.0290319 ns** ≥0、hold WNS **+0.1187213 ns** ≥0、TNS 0、DRC 0、antenna 0；全量 1000 题在 RTL（`results/cpu-1000-rtl/cpu-1000-rtl.json`）与同一最终布线后网表 `6_final.v`（`results/cpu-1000-gate/cpu-1000-gate.json`，零延迟 Verilator 功能门级）双矩阵均通过：基线/优化各 1000/1000 golden 逐位一致，逐题周期几何平均均为 **1.34205×（+34.20%，≥0.1%）**，门级逐题 cycles/instructions/ibus/dbus 与 RTL 完全相同，999/1000 变快结论一致；另有零延迟 Verilator 完整 11-token 门级交互（`verilator-gate-chat-console.txt`）与 Icarus 标注/短跑证据。诚实边界：布线后门级矩阵为功能门级仿真（非 SDF 时序仿真），时序裕量由最终 SPEF OpenSTA 签核给出；Icarus SDF 完整 11-token 长跑仍在运行、未宣称完成。
- **D.3 说清原因**：已完成逐项关闭改动的交互 RTL 消融（B2.2 表）：关闭 Q5.11 快速路径 +2.583M cycles（+26.7% vs optimized）、关闭 Q10.22 快速路径 +1.269M（+13.1%）、关闭内联 +0.298M（+3.1%）、恢复 baseline +2.398M（+24.8%）；计数器：指令 -4.96%、I-bus -69.69%、D-bus -7.91%，与“减少 P3 定点转换和取指流量”解释一致，但 I-cache 使各因子不可简单相加（`no_q5_fast` 的 I-bus 反增到 4.905 MB）。完整数据在 `results/ablations-2026-12-17/`。
- **D.4 小模型变快**：主指标按 P3 改动取**整次会话周期**（100 MHz 换算 ms），同时报告首 token 与每 token。one-shot RTL 同一冻结题（`results/baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt`，`results/nanochat-timing-table.json`）：

  | 时间指标 | baseline cycles | optimized cycles | 100 MHz baseline ms | optimized ms | 变化 |
  |---|---:|---:|---:|---:|---:|
  | 首个 token（prefill+第 0 token） | 3,368,158 | 2,693,065 | 33.682 | 26.931 | **-20.04%** |
  | 第 1–10 个 token 平均（每 token） | 849,238.7 | 700,508.8 | 8.492 | 7.005 | **-17.51%** |
  | 整次会话（status 行总 cycles） | 11,860,794 | 9,698,379 | 118.608 | 96.984 | **-18.23%** |

  独立交互 RTL 构建（`interactive/results/chat-sqrt5.txt` 与 `results/ablations-2026-12-17/baseline_chat.log`/`optimized_chat.log`）：整次会话 12,061,254→9,663,201 cycles（120.613→96.632 ms，**-19.88%**），instructions 6,810,187→6,472,184，ibus 4,061,984→1,015,872，dbus 1,765,260→1,693,676，token 均为冻结 11 个且 status=0。门级零延迟 Verilator 最终网表的固件计时器 cycles=9,663,181（与 RTL 9,663,201 差 20），tb 完整会话 10,686,632 cycles（含 boot/驱动），status=0、11 token 完全一致。主指标整次会话均降低超过 2%（one-shot -18.23%，交互 -19.88%）。
- **D.5 代价报全**：NanoChat 侧已测并报告：指令数 6,810,188→6,472,185（-4.96%）、I-bus bytes 3,691,136→1,118,752（-69.69%）、D-bus bytes 1,783,852→1,642,764（-7.91%）；P1 cycles 261,995→271,881（**+3.77%**，增加 9,886 cycles，小于 5% 建议目标），P2 992,141→897,966（-9.49%）；消融中 `no_q5_fast` 相对 baseline 慢 184,726 cycles（+1.5%），相对 optimized 慢 2,582,779（+26.7%）。全量 1000 题变慢清单已完整生成（`results/cpu-1000-rtl/cpu-1000-rtl.json`）：999 题变快、0 题持平、1 题变慢——ordinal 281 `P1-MINI-29` seed 2（`scale-negative-inf`，NUMERIC_ERROR 提前返回）1,300→1,396 cycles（周期 **+7.38%**，速度 -6.88%），指令数同为 591，D-bus bytes 312→540；分算子最小提速：P1 -6.88%（上述 1 题）、P2 +2.87%、P3 +1.32%。面积：最终 A2 8,191,850 um²/29%（所有固件方案共用同一 CPU RTL，无面积增量）；功耗：基线物理窗口 p3-seed01 170.471 mW（内部 121.797、开关 48.253、漏电 0.422），p3 11 次均值 184.026 mW、p3 平均能量 9.875e-5 J（`cpu_power_summary.json`），最终 A2 新网表功耗回放未测；能耗估算（同平均功耗假设）已标明非实测。门级 1000 题矩阵（`results/cpu-1000-gate/cpu-1000-gate.json`）确认同样 999 题变快、0 题持平、1 题变慢（同一 ordinal 281 `P1-MINI-29` seed 2，1,300→1,396 cycles，+7.38%），且逐题周期/指令/总线计数与 RTL 相同。未测/未完成：Icarus SDF 全 11-token、最终 A2 活动功耗回放、GDS 合并。
- **A4.2 运行元数据**：基线 `cpu/assets/data/records/cpu.jsonl` 逐条含 `seed`、`prng`、`input_sha256`；2026-12-17 交互消融的逐变体元数据已补到 `cpu/optimizations/p3-cpu-fast-numeric/results/ablations-2026-12-17/interactive_ablations.json` 与 `run_provenance.json`（`seed=0`，确定性 argmax 无 RNG，冻结镜像 `sqrt5-image` 的 `image_sha256=ac09f07c…cb6d3`、manifest/header SHA-256、各 transcript SHA-256）；主 `results/metrics.json` 也补了 `seed=0` 与 `input_sha256=ac09f07c…cb6d3`。1000 题 D.1 的每臂输入镜像/源码哈希在 `results/cpu-1000-rtl/{baseline,optimized}/input-manifest.json`、`inputs.json` 与 `provenance.json`（golden `vectors.jsonl` SHA-256 `b96fc48d…`，baseline/optimized scalar 源 SHA-256 `9df7244e…`/`0b14ca33…`，原始 transcript SHA-256 见 `raw/SHA256SUMS`）；最终 A2 网表门级双臂的固件 ROM 字镜像、BIOS、SDRAM init 镜像、最终网表 `6_final.v` SHA-256 与原始 transcript/编译/运行日志 SHA-256 在 `results/cpu-1000-gate/provenance.json`、`raw/SHA256SUMS` 和 `*/inputs.json`。
