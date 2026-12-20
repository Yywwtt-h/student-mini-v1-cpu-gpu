# GPU 综合报告（优化、正确性、手算对照与证据索引）

生成日期：2026-12-18。范围：GPU 侧工作包与 GPU-only 证据；未触碰 CPU 侧文件。
本报告把评分所需的报告证据集中在一处；数字由 `gpu/analysis/scripts/build_report.py` 从 JSON/CSV 重新生成，避免正文与数据不一致。

## 1. 范围、基线与版本绑定（A1.4 / A4.2 / A4.3）

- 平台：GPU。冻结记录：`gpu/assets/data/records/gpu.jsonl`，1000 条，SHA-256 `bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee`；golden vectors SHA-256 `b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974`。
- 优化补丁：`gpu/optimizations/p3-gpu-fast-numeric/patches/0001-p3-gpu-fast-numeric.patch`（SHA-256 `b6d538d5f5151d72396896b97925866c0d5538422d67ebd3f6f70cd48a80b096`），只修改 `software/student_mini_scalar.c` 的设备端 P3 数值路径；GPU 硬件 RTL/netlist、时钟、输入和 golden 未变。Nano 补丁 `0002-gpu-native-nano-p3-fast-numeric.patch` 同样只修改设备端。
- P2 补丁：`gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch`（SHA-256 `738fcb8d653af2a4f83b10b57e8c2a753abcfdcadb0f07870584cc5f5394cf5f`），在 P3-patched 父源 `9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9` 上只增加 `op==2` 设备端快速数值路径；P2 最终设备源 `student_mini_scalar_p2.c` SHA-256 `a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d`。P3/P2 均为设备端标量软件优化，GPU 硬件 RTL/netlist、时钟、输入和 golden 未变，CPU/host 分支未改。
- 优化后最终标量源 SHA-256：P3-only `9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9`，含 P2 的最终源 `a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d`；早期 RTL 重放/代表门级所用边界 `project-banked.v` SHA-256：`bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`；最终重建 release 等效边界（含 57-cycle FPU sign-cut/initial-difference、signed33 乘数 cut、SRAM idle-read hold、icache latency 3、FMA split/perf delta；`tools/reconstruct_final_boundary.py`）`project-banked.v` SHA-256：`77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d`，用于 Nano 单题门级重放与 GPU 算子全量门级矩阵。
- 工具链/模型/测试集版本：
  - 工具版本（`conditions.json` `tool_versions`）：ORFS `aabf2a39`，OpenROAD `90e29809c3`，OpenSTA `3.1.0`，Yosys `0.69`，Verilator `5.050`，Vortex `b8c5a24`，OpenRAM `1.2.50`。
  - 标准单元 Liberty：`sky130_fd_sc_hd__tt_025C_1v80.lib`，SHA-256 `ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9`；工艺角 `sky130hd tt`，电压 1.8 V，温度 25 °C。
  - Nano 模型：NanoChat 11,344 个 int8 参数，1 layer、hidden 16、1 head、vocab 256、context 32、max generated 12；字符词表 106 字符 + 6 special = 112 个已用 id；模型卡 `gpu/assets/data/nano/model-card.json`（状态 `PASS`，mismatches/holds = 0/0）。

### 1.1 结果文件中的 seed / 输入校验值（A4.2）

| 结果文件 | seed 记录 | 输入校验值 | 说明 |
|---|---|---|---|
| `gpu/optimizations/p3-gpu-fast-numeric/results/metrics.json` / `metrics.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | 1000 条 RTL 重放主结果；`provenance.json` 记录 records/vectors/boundary/source/patch SHA |
| `gpu/optimizations/p2-gpu-fast-numeric/results/metrics.json` / `metrics.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | P2 340 条×classes 0/4/7 RTL 重放；`provenance.json` 记录预测/补丁/父源/最终源/build/inputs SHA |
| `gpu/optimizations/p2-gpu-fast-numeric/results/full1000-metrics.json` / `.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | 最终 P3+P2 源单次全 1000 条×classes 0/4/7 RTL；`full1000-provenance.json` 绑定源/补丁/边界/build SHA |
| `gpu/optimizations/p2-gpu-fast-numeric/results/comparison.json` / `comparison.md` | 逐 case 聚合（源记录带 seed） | 逐 case/逐记录来自 `metrics.json` 的 `input_sha256` | 预测 vs 实测全 34 case 并排表 |
| `gpu/optimizations/p2-gpu-fast-numeric/results/posthoc-ablation.json` | 逐条 `rows[o].seed` | 逐条 `rows[o].input_sha256` | post-hoc 偏差分解 10 条代表 ordinal（3 个变体，均逐位匹配 golden/final） |
| `results/ablations.json` | 每个 sample 已补 `seed` | 每个 sample 已补 `input_sha256` | 另记录 `boundary_project_banked_sha256`、`records_sha256`、`vectors_sha256`、`prng` |
| `results/native-metrics.json` | 顶层及每个 `questions[i]`/baseline/optimized/first-token/`open_question` 记录 `seed=0`，并注明确定性 argmax 无 RNG | 每个记录补 `input_image_sha256`（image.bin SHA）、`prompt_tokens`、`question` | 来源：12 个 frozen selected image manifest + 开放问题 input-only image（`根号5等于几？`）；`native-provenance.json` `full12` 记录各长度 work/run SHA |
| `results/native-provenance.json` | 补 `seed_semantics` | 绑定 build/binary/run/record SHA | 与 `native-metrics.json` 互相对应 |
| `results/gate-replay.json` | 每条记录已补 `seed` | 每条记录已补 `input_sha256`、`trace_sha256` | 另记录 records/vectors SHA（4 条早期边界代表记录） |
| `results/gate-matrix.json` / `gate-matrix.csv`（及 `-optimized/-baseline.json`） | 逐条 `operator`/`case_id`/`seed`（1000 条） | 逐条 `input_sha256`、`baseline_trace_sha256`、`optimized_trace_sha256` | 最终重建边界 1000+1000 门级矩阵；另含 `vgatesim`/program SHA、checked/mismatch/races 与逐题 gate speedup |
| `results/nano-gate-replay.json` | 问题 `嗨`（`prompt_tokens`、golden/native tokens） | `image_sha256`、`port_trace_sha256`、RTL transcript SHA | 最终重建边界 Nano 单题门级 replay；含 `mem_rsp_error_i` 0 校验与旧边界/stale program 说明 |
| `gpu/assets/power/completion.json` | 每记录 `seed` | 每记录 `input_sha256`（30 条 p1/p2/p3 记录） | 每个 seed 的 SAIF/activity SHA 也在 `records` 中 |

### 1.2 原始日志/数据副本（A4.3）

- `gpu/evidence/raw/` 保存了本报告引用的原始日志压缩副本，共 122 个文件：`gpu/evidence/raw/fullchip-sta-v3/sta-real.log.gz`、`gpu/evidence/raw/top-v3/`（route/finish/audit JSON 与日志）、`gpu/evidence/raw/nano/`（4 题 baseline/optimized + first-token 的 transcript；`raw/nano/full12/` 另有全部 12 题新增 prompt 长度的 18 条 baseline/optimized transcript 与开放问题 image/manifest/host-golden；`raw/nano/gate-opt-daf/` 为 Nano 单题最终边界门级 replay 原始命令/日志/trace/边界回执，`raw/nano/gate-opt-daf-macro-order/` 为 OpenRAM 同沿读写顺序根因证据，`raw/nano/gate-opt-daf-stale-boundary/` 为旧边界失败记录）、`gpu/evidence/raw/gate-replay/`（4 条代表回放日志、`port-fix/` 端口位序修复 diff/校验、`verilator-engine/` Verilator 门级引擎模型/构建/校验记录）、`gpu/evidence/raw/gate-matrix/`（优化后/优化前各 1000 条门级矩阵 summary、qualify 与全部 2000 条 per-ordinal 结果 JSONL）、`gpu/evidence/raw/p2/`（4 条代表 P2 ordinal、最终源 P1 ordinal 0 与 P3 ordinal 660 的 record/transcript，以及全部 1020 条 P2 record 的 `all-records.jsonl.gz` 索引）。所有文件哈希列在 `gpu/evidence/raw/SHA256SUMS`。
- v3 全芯片 STA 工作包已有 `gpu/evidence/fullchip-sta-v3/fullchip.rpt`、`completion.json`、`6_report.json`、`5_2_route.json`、`audit.log`；其 STA 详细 fields 报告与手算输入输出在 `gpu/evidence/handcalc/sta-fields/`。
- `gpu/evidence/handcalc/conditions.json` 给出条件字段和来源；`power-abcvf.json/csv`、`logical-effort-vs-sta.json/csv`、`elmore-vs-spef.json/csv` 给出可机读的手算与 STA/SPEF 对照。

### 1.3 一键安装/复现脚本（A4.1）

- 工作包自带 `gpu/sources/scripts/install_and_run_p1_p4.sh`：从 APT 包、Python 锁文件、版本锁定源码到 ORFS/SKY130 工具链安装，并可跑 P1–P4 golden/RTL/PPA（支持 `--phase setup|golden|rtl|ppa`、`--project`、`--yes`、`--skip-openroad`；日志在 `build/setup-logs/`）。该脚本属于冻结 `gpu/sources` 原工作包；本轮未在全新机器上重新执行它，因此只作为安装/运行入口证据，不把未验证的从零安装写成已测通过。
- GPU 侧已准备的 WSL 环境上一键入口：`bash gpu/analysis/reproduce_gpu_all.sh evidence|collect|p2-run|nano-build|nano-run|all`（统一调用 `reproduce_gpu_evidence.sh`、`copy_raw_evidence.sh`、P2 构建/运行/收集与 Native Nano 12 题运行/收集脚本；`SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh` 可跳过约 20 分钟 v3 STA fields）；P2 快数值重放：`tools/build_p2_rtl.sh` → `tools/run_p2_rtl.sh <shard> 4` → `tools/collect_p2_provenance.py` / `collect_p2_metrics.py` / `collect_p2_full1000.py`；Nano 12 题/开放问题与 P3/门级代表性重放脚本在 `gpu/optimizations/p3-gpu-fast-numeric/tools/`。Vortex/chipStar/OpenSTA/v3 物理资产的从零安装仍需按 `gpu/README.md` 与 `gpu/analysis/README.md` 的 WSL 路径说明准备，未提供并验证一个完全从零安装这些 GPU 专用工具的一键脚本。

## 2. 正确性与优化结果（A1/A2/D）

- 1000 条 GPU RTL 重放（P3 330 + P1 330 + P2 340）全部完成：`records_measured=1000`，`mismatches=[]`，`class_drift=[]`；P3 valid 250 条、P3 330 条几何平均 **1.97605×**，全 1000 条 **1.25750×**（`metrics.json` `summary`；`README.md` 表格一致）。P1 1.00680×、P2 1.00628×；最差题 1.00160×，无变慢题。
- P2 优化（补丁 `0003`，独立工作树 `2beeff…94681c`，同一重建 release 边界/时钟/输入）：340 条 P2 record × counter classes 0/4/7 共 1020 runs 全部完成，`mismatches=0`、`class_drift=0`，每条输出逐位匹配冻结 baseline 与 golden；全 340 geomean **1.10855×**（预注册预测 1.01812×），260 OK geomean **1.13838×**（预测 1.02376×），min 1.01603× / max 1.23336×；mean cycles 129,366.55→113,906.76（总周期 43,984,627→38,728,300，省 5,256,327），mean instructions 11,211.66→9,770.02（共省 490,160 条）。
- 在含 P2 补丁的最终源（`a200459…9089d`，补丁 0003 on P3 父源）同一工作树重跑全部 1000 条×classes 0/4/7：`records_measured=1000`，`mismatches=0`，`class_drift=0`，全 1000 条 geomean **1.31368×**（valid 770 **1.41790×**，min 1.01603× / max 2.69145×）；分算子 P1 **1.03856×**（330）、P2 **1.10855×**（340）、P3 **1.97931×**（330）。mean cycles 179,371.84→115,586.89（总 179,371,840→115,586,893，−35.56%），mean instructions 15,871.86→9,971.83；class 4/7 访存：D-cache accepted 8B requests 1,920,863→1,565,366（−18.5%），DMA accepted blocks 27,078,912→25,216,640 bytes（−6.9%）。这是 P3+P2 单一最终源的 GPU RTL 结果（`results/full1000-metrics.json`、`full1000-provenance.json`）。注意 P2 补丁源码只改 `op==2` 分支；最终 build 的 P1 源码路径未改但其 geomean 从 P3-only build 的 1.00680× 变为 1.03856×（逐位 golden 不变），来自新增 P2 函数/分支后编译器内联与代码生成变化（P1 mean instructions 9,542.3→9,218.7 vs P3-only 9,539.8；约每 query 行省 ~365 条指令）；不要把 P1 的这部分增益当作新的 P1 算法改动。P3 1.97931× 与 P3-only build 1.97605× 的微小差异同为代码布局效应。
- Host 等价性：`results/host-equiv.txt` 16,501,000 次比较，0 失败；A1 数据类型/范围/舍入与饱和的逐位等价论证见 `design.md` 第 61–77 行。
- 布线后门级重放：有 4 条早期官方 gatesim 代表记录（P3 660、P1 0、P2 330 原 P3 build，以及 P2 补丁 0003 最终源 ordinal 330），均 0 mismatched cycles / 0 races（`results/gate-replay.json`；新增 P2 final 记录 gatesim 131.85 s / 112,338 checked cycles，output bits 与 golden 一致；trace wrapper teardown 退出 -11 已注明）；这 4 条代表记录使用早期边界 `bf9002…fa03`，其边界差异已由下述最终重建边界全量矩阵与 Nano 记录单独说明。另外已生成并验证优化后/优化前各 1000 条 RTL 端口 trace 矩阵（`trace-matrix-optimized.json` / `trace-matrix-baseline.json`：最终重建边界 `77865a9f…c938964d` 下 1000/1000 trace 完整、输出 1000/1000 匹配 golden，逐题 cycles/instructions 与早期边界结果 1000/1000 相同（0 差异；trace 字节仅在未限定的 idle `mem_req_data_o` 字段不同），RTL 边界 geomean 1.31354×），并用验证过的 `gatesim_eq3` 做了 2 条/4 条优化后门级 pilot（0 mismatch/0 race；2 条 136.4 s wall、4 条 288.0 s wall，`gate-matrix-pilot.json`）。
- **全量布线后门级矩阵（GPU 算子 1000+1000）**：优化后/优化前各 1000 条 record 在最终重建边界 `77865a9f…c938964d` 的 RTL 端口 trace 上，于路由后 top + 四块网表用 Verilator 5.050 编译的冻结门级网表引擎 `vgatesim`（Liberty 真值表零延迟标准单元 + 读旧值 OpenRAM 宏模型；由修正全部六个 mem-port 向量（含 `mem_rsp_error_i`）位序后的 replay-top 直接编译；代表记录含 normal/dma-error 与 gatesim_eq4 交叉校验见 `gpu/evidence/raw/gate-replay/verilator-engine/build.json`）全部回放完成（`all_complete=True`，optimized checked cycles 118,969,473，baseline checked cycles 182,766,672，optimized total gate cycles 118,977,473，baseline total gate cycles 182,774,672）；mismatched cycles **0**（baseline **0**）、races **0**；逐题基线/优化后门级周期 geomean **1.30768×**（min 1.01430× / max 2.65100×），分算子：p1 330 条 1.03735×, p2 340 条 1.10569×, p3 330 条 1.95956×。结果 `results/gate-matrix.json` / `gate-matrix-optimized.json` / `gate-matrix-baseline.json` / `gate-matrix.csv`（GPU D.2 的布线后网表全量正确性与提速≥0.1% 证据成立；硬件未变，release 物理签核沿用）。
- Nano（D.4/A3）：全部 **12 题**冻结问题 GPU RTL（baseline+optimized；26 runs 含开放问题 probe）均 complete 且输出 token 与 golden 逐 token 一致；12 题 whole-session geomean **1.3046×**（min 1.2661× / max 1.3345×）；`一加一？` session 8,394,731→6,354,437 cycles（1.3211×），首 token 4,344,767→3,048,018（1.4254×），后续 per-token 1,012,491→826,604.8（1.2249×）；host 等价 1,212/1,212 通过。开放问题 `根号5等于几？`（prompt 10 tokens，复用 length-10 kernel）GPU RTL baseline/optimized tokens 均为 `[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`、与 host golden 一致，输出原文“**我无法获知实时天气。**”；这是模型从天气领域模板学到的回退句，不是正确 √5 计算，如实记录（A3.2/A3.3/A3.4）。 **Nano 布线后网表 token 复现（A3.5）**：问题 `嗨`（RTL 转录题，golden tokens `[23, 52, 109, 4]`），在最终重建 release 等效边界 `77865a9f…c938964d`（含 57-cycle FPU sign-cut/initial-difference、乘数 cut、SRAM read-hold、icache latency 3、FMA split/perf delta）上录制 RTL 端口 trace（E 4511921，RTL 4,508,080 cycles）并在同一路由后 top+四块网表 replay（`gatesim_eq4`，OpenRAM 同沿读写冲突按 RTL Verilator 语义读旧值）：checked cycles 4,511,913，mismatched **0**，races **0**；token 与 RTL/golden 一致 `[23, 52, 109, 4]`（旧边界 `bf9002…fa03` 因缺 FPU/乘数/SRAM hold 补丁在 123139 失败，失败记录保留在 `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/`；OpenRAM 同沿读写冲突根因见 `gpu/evidence/raw/nano/gate-opt-daf-macro-order/`）。证据 `results/nano-gate-replay.json`、`NANO.md`、`gpu/evidence/raw/nano/gate-opt-daf/`（单题门级复现，其余 11 题未在门级重跑）。
- 物理状态（与 P3 软件优化分开）：冻结 release 物理 PASS；GPU-only 10000 µm 重签核 v3 顶层 DRC 0、天线 0、PDM PASS，但块残余 DRC 0/0/1/0、天线 9，全芯片 setup WNS −19.302 ns / hold −1.511 ns，因此 100 MHz 重签核仍为 **HOLD**（`gpu-physical-signoff.json`、`top-route-v3.json`）。

### 2.1 三个算子与 CPU/GPU 实现差别（C.1）

- 数值格式（`gpu/sources/grading/student-mini/spec.json`）：输入 int8 `[-128,127]`，点积 int32，score/权重中间量按现有合同使用 signed Q5.11、exp 输出 Q1.15，最终输出 BF16-RNE 并饱和；scale 为有限正 fp32，范围 `[2^-16, 2^16]`。
- P1（attention top-k）：先 `dot(index_query,index_key,8)` 排序选出 top-k tokens，再对选中 token 计算 `dot(query,key,12)` 并转 Q5.11，用 `course_exp_neg_q15` 做 Q5.11→Q6 LUT 的 exp 归一化/加权平均（Q16 中间值），最后按 `total.sum` 做 RNE 除法、乘 value scale、BF16-RNE 输出。
- P2（split-page attention）：与 P1 共用 score→Q5.11、exp、update/merge 权重累积和 BF16 输出，但没有 top-k 排序；每个 page/chunk 独立累积后按 split 顺序 merge（`valid` 标志、max 稳定化、Q15 权重、RNE），最后按 `splits` 分块顺序合并成同一加权平均。
- P3（MoE）：每行取 expert，`dot(x,gate/up,16)` 乘 input*gate/up scale 后转 Q5.11；SiLU 在 Q11→Q6 LUT 上计算，乘以 up 得 Q22 中间值，再按 intermediate scale 做 RNE+饱和到 INT8；对 down 投影做 int32 点积并乘 down*intermediate*route scale，输出 BF16-RNE；输入校验/错误状态在进入 fast path 前保持不变。
- CPU vs GPU 差别：CPU/host 走 `software/student_mini_scalar.c` + `software/operator_scalar.c` 的普通 C 标量路径；GPU device build 把 `integration/vortex/platform_full.cu` 中的 `course_*` 数值 helper 映射为 `noinline,optnone` B0 函数，并把同一 scalar kernel 映射到 Vortex core 上运行。P3/P2 的新增 patch 都只在 `__HIP_DEVICE_COMPILE__ || __CUDA_ARCH__` 下替换 device 数值 helper，host/CPU 分支保持原语义；RTL 与 host 结果逐位一致见 `host-equiv.txt`/`metrics.json`。

## 3. 测试条件表（B3.2）

| 项目 | 数值/来源 |
|---|---|
| 工艺角 | sky130hd tt；`sky130_fd_sc_hd__tt_025C_1v80.lib`（SHA-256 `ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9`） |
| 电压/温度 | 1.8 V / 25 °C（`conditions.json`；`gpu/assets/power/completion.json` `corner`） |
| 时钟 | core_clock 10.0 ns（100 MHz）；io_clock 虚拟时钟 10.0 ns、latency 4.5 ns、I/O delay 0.5 ns；`fullchip-sta-v3/fullchip.rpt`、`gpu/assets/physical/top/6_final.sdc`、`gpu/config/gpu_constraint.sdc` |
| 翻转率来源 | `gpu/assets/power/p1-seed01/window.saif.gz`（门级 SAIF 回放，非 vectorless）；窗口 1,080,030,000 ps = 0.00108003 s，checked_cycles 108,003，total_toggles 6,838,599,456；每个 net 的 TC 用于 `power-abcvf.json`；seed01 top annotation 99.78%，30 条记录最小 97.53% |
| 功耗报告条件 | 100 MHz，tt/1.8 V/25 °C；`gpu/assets/power/p1-seed01/power.rpt.gz` top internal 0.2296 mW、switching 0.5984 mW；`completion.json` 全芯片 p1-seed01 dynamic 1263.180 mW |
| RTL 重放条件 | 10 ns 时钟；同一重建 release 边界（`bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`）；P3 counter classes 0/4/7；每记录 seed/input 见 `metrics.json` |
| Nano 条件 | 冻结 backend `simx` 的 12 题 session；GPU mapped-core RTL 全部 12 题 baseline+optimized（另开放问题 probe）于 boundary `ae31e53cebd3…`、10 ns 时钟（100 MHz）、PERF=1；host 等价 1,212 sessions（`conditions.json` `nano`、`native-metrics.json`） |
| 物理 v3 条件 | top die 10000 µm、通道 843.88 µm、10 ns；状态 `HOLD for 100 MHz full-chip timing and residual block DRC/antenna` |

## 4. 手算与工具对照（B1）

### 4.1 B1.1 关键路径手算（逻辑努力逐级估算 vs STA）

取 `gpu/evidence/fullchip-sta-v3/fullchip.rpt` 最差 setup 路径（q2 icache SRAM `dout1[15]` → capture flop D，`gpu/evidence/fullchip-sta-v3/fullchip.rpt` 第 1 条路径，slack -19.302 ns）。`gpu/evidence/handcalc/sta-fields/sta-fields.rpt` 用同一 v3 netlist+SPEF 导出每级 `Fanout/Cap/Slew/Delay/Time`，其中输出 cell 行给出 cell delay，下一 input-pin 行给出抽出的 wire delay。

方法：从 `sky130_fd_sc_hd__tt_025C_1v80.lib` 的 NLDM 表在理想输入 slew 10 ps 下拟合每级 `delay = d0 + R*C_L`；以 `inv_1` 定义 `τ = R_inv*C_in_inv`；得到特征化逻辑努力 `g = R_cell*C_in_pin/τ`、寄生 `p = d0/τ`；负载取 SPEF ground cap + Liberty load pin cap（即不含 coupling cap 的 cell/RC 有效负载，另列 STA `Cap` 含 coupling 值）。逐级 `d_LE = τ(g*h+p)`，与 STA 的 cell delay（同路径、排除 wire delay）对照。完整 43 级表在 `gpu/evidence/handcalc/logical-effort-vs-sta.csv`，下面列出全部 43 级：

| # | 实例 | cell | in/out pin | slew_in (ns) | C_eff (pF) | h | g | p | d_LE (ns) | STA cell (ns) | 误差 |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `wire58992` | `clkbuf_2` | A/X | 0.1747 | 0.01206 | 5.53 | 0.669 | 7.01 | 0.1104 | 0.1974 | -44.1% |
| 1 | `wire58991` | `clkbuf_2` | A/X | 0.0744 | 0.01332 | 6.11 | 0.669 | 7.01 | 0.1144 | 0.1719 | -33.4% |
| 2 | `wire58990` | `buf_2` | A/X | 0.0959 | 0.01536 | 8.89 | 0.415 | 8.18 | 0.1223 | 0.1873 | -34.7% |
| 3 | `wire58989` | `buf_6` | A/X | 0.0729 | 0.01534 | 3.32 | 0.432 | 7.77 | 0.0949 | 0.1401 | -32.3% |
| 4 | `wire58988` | `buf_6` | A/X | 0.0355 | 0.01299 | 2.81 | 0.432 | 7.77 | 0.0926 | 0.1270 | -27.1% |
| 5 | `wire58987` | `buf_4` | A/X | 0.0384 | 0.00919 | 3.83 | 0.319 | 9.25 | 0.1079 | 0.1530 | -29.5% |
| 6 | `wire58986` | `buf_6` | A/X | 0.0480 | 0.01791 | 3.88 | 0.432 | 7.77 | 0.0974 | 0.1315 | -26.0% |
| 7 | `wire58985` | `buf_2` | A/X | 0.0372 | 0.08274 | 47.91 | 0.415 | 8.18 | 0.2892 | 0.3843 | -24.7% |
| 8 | `wire58984` | `buf_2` | A/X | 0.4054 | 0.00734 | 4.25 | 0.415 | 8.18 | 0.1025 | 0.2783 | -63.2% |
| 9 | `wire58983` | `buf_6` | A/X | 0.0473 | 0.00747 | 1.62 | 0.432 | 7.77 | 0.0873 | 0.1161 | -24.8% |
| 10 | `wire58982` | `buf_6` | A/X | 0.0256 | 0.00329 | 0.71 | 0.432 | 7.77 | 0.0832 | 0.0992 | -16.1% |
| 11 | `wire58981` | `buf_4` | A/X | 0.0205 | 0.00339 | 1.41 | 0.319 | 9.25 | 0.1000 | 0.1158 | -13.7% |
| 12 | `wire58980` | `clkbuf_2` | A/X | 0.0248 | 0.01624 | 7.45 | 0.669 | 7.01 | 0.1236 | 0.1728 | -28.4% |
| 13 | `wire58979` | `clkbuf_2` | A/X | 0.1261 | 0.01059 | 4.86 | 0.669 | 7.01 | 0.1058 | 0.1927 | -45.1% |
| 14 | `wire58978` | `buf_4` | A/X | 0.0945 | 0.01639 | 6.83 | 0.319 | 9.25 | 0.1178 | 0.1796 | -34.4% |
| 15 | `wire58977` | `buf_6` | A/X | 0.0485 | 0.02643 | 5.72 | 0.432 | 7.77 | 0.1056 | 0.1391 | -24.1% |
| 16 | `wire58976` | `clkbuf_2` | A/X | 0.0448 | 0.00612 | 2.81 | 0.669 | 7.01 | 0.0916 | 0.1634 | -43.9% |
| 17 | `wire58975` | `buf_2` | A/X | 0.1039 | 0.01351 | 7.83 | 0.415 | 8.18 | 0.1178 | 0.1883 | -37.5% |
| 18 | `wire58974` | `buf_6` | A/X | 0.0699 | 0.01207 | 2.61 | 0.432 | 7.77 | 0.0917 | 0.1378 | -33.4% |
| 19 | `wire58973` | `buf_6` | A/X | 0.0345 | 0.00633 | 1.37 | 0.432 | 7.77 | 0.0862 | 0.1257 | -31.4% |
| 20 | `wire58972` | `buf_4` | A/X | 0.0398 | 0.00973 | 4.05 | 0.319 | 9.25 | 0.1087 | 0.1548 | -29.8% |
| 21 | `wire58971` | `buf_6` | A/X | 0.0497 | 0.01751 | 3.79 | 0.432 | 7.77 | 0.0970 | 0.1335 | -27.4% |
| 22 | `wire58970` | `buf_6` | A/X | 0.0408 | 0.01615 | 3.50 | 0.432 | 7.77 | 0.0957 | 0.1315 | -27.3% |
| 23 | `wire58969` | `buf_6` | A/X | 0.0406 | 0.01599 | 3.46 | 0.432 | 7.77 | 0.0955 | 0.1270 | -24.8% |
| 24 | `wire58968` | `buf_6` | A/X | 0.0370 | 0.01249 | 2.70 | 0.432 | 7.77 | 0.0921 | 0.1231 | -25.2% |
| 25 | `wire58967` | `buf_6` | A/X | 0.0353 | 0.01499 | 3.24 | 0.432 | 7.77 | 0.0945 | 0.1227 | -23.0% |
| 26 | `wire58966` | `buf_6` | A/X | 0.0348 | 0.00959 | 2.08 | 0.432 | 7.77 | 0.0893 | 0.1233 | -27.6% |
| 27 | `wire58965` | `buf_6` | A/X | 0.0356 | 0.00585 | 1.27 | 0.432 | 7.77 | 0.0857 | 0.1187 | -27.8% |
| 28 | `wire50578` | `buf_2` | A/X | 0.0324 | 0.00203 | 1.18 | 0.415 | 8.18 | 0.0893 | 0.1063 | -16.0% |
| 29 | `wire50577` | `buf_2` | A/X | 0.0223 | 0.00713 | 4.13 | 0.415 | 8.18 | 0.1019 | 0.1171 | -13.0% |
| 30 | `wire50576` | `buf_6` | A/X | 0.0336 | 0.01310 | 2.83 | 0.432 | 7.77 | 0.0927 | 0.1137 | -18.5% |
| 31 | `wire50575` | `buf_6` | A/X | 0.0284 | 0.01104 | 2.39 | 0.432 | 7.77 | 0.0907 | 0.1135 | -20.1% |
| 32 | `wire50574` | `buf_6` | A/X | 0.0306 | 0.01014 | 2.19 | 0.432 | 7.77 | 0.0899 | 0.1160 | -22.5% |
| 33 | `wire50573` | `buf_6` | A/X | 0.0321 | 0.01231 | 2.66 | 0.432 | 7.77 | 0.0919 | 0.1161 | -20.8% |
| 34 | `_249081_` | `a221oi_4` | A1/Y | 0.0312 | 0.01115 | 1.32 | 3.556 | 11.59 | 0.1680 | 0.3600 | -53.3% |
| 35 | `place40628` | `buf_4` | A/X | 0.3236 | 0.14370 | 59.88 | 0.319 | 9.25 | 0.2923 | 0.4236 | -31.0% |
| 36 | `_249082_` | `a21oi_1` | B1/Y | 0.6341 | 0.00265 | 1.14 | 1.954 | 3.62 | 0.0603 | 0.0809 | -25.5% |
| 37 | `place40097` | `buf_4` | A/X | 0.1216 | 0.02959 | 12.33 | 0.319 | 9.25 | 0.1359 | 0.1963 | -30.8% |
| 38 | `wire48316` | `buf_16` | A/X | 0.0566 | 0.31903 | 23.39 | 0.656 | 9.00 | 0.2511 | 0.2022 | +24.2% |
| 39 | `_249086_` | `mux4_2` | A2/X | 8.9083 | 0.00936 | 5.39 | 0.480 | 31.76 | 0.3541 | 2.9973 | -88.2% |
| 40 | `place39582` | `buf_12` | A/X | 0.2197 | 0.48440 | 52.73 | 0.480 | 8.63 | 0.3499 | 0.2735 | +27.9% |
| 41 | `_249087_` | `nand2_1` | B/Y | 8.1461 | 0.00203 | 0.87 | 1.258 | 2.54 | 0.0375 | 1.3184 | -97.2% |
| 42 | `_249088_` | `o21ai_0` | B1/Y | 0.8823 | 0.00224 | 1.35 | 1.536 | 2.88 | 0.0510 | 0.2015 | -74.7% |

- 汇总：43 级 `Σd_LE = 5.2572 ns`，`ΣSTA cell = 11.1723 ns`，STA 抽出 wire delay `Σ = 8.8852 ns`，STA 数据路径总延时 `= 20.0575 ns`（macro 到 capture D 的 arrival 差）。
- 逐级误差：平均绝对误差 **33.12%**，中位数 **27.79%**，26/43 在 ±30% 内、38/43 在 ±50% 内；最大偏差为 `_249087_`（`nand2_1`）**-97.2%**（input slew 8.146 ns）。

### 4.2 B1.2 长连线手算（Elmore vs 抽出的 wire delay）

方法：对 q2 路由 SPEF（`gpu/evidence/ul-9000-final/6_final.spef`）逐 net 读取 `*RES`/`*CAP`，从 driver pin 在 RC 树上做 Elmore 递推：`T = Σ_{edge on root→load} R_edge * C_downstream(edge)`（`R[Ω]*C[pF]*1e-3 = ns`）。基线 `elmore_local` 把每个 coupling cap 记到其在 SPEF 中第一个（local）节点；同时给出 `elmore_half`（两端各半）和 `elmore_drop`（忽略 coupling）的敏感性。STA 抽出的 wire delay 取自 `sta-fields.rpt` 中下一输入 pin 行的 `Delay`（cell delay 与 wire delay 已由 OpenSTA 分列）。

| 驱动实例 | cell | net | SPEF total cap (pF) | coupling (pF) | Elmore local (ns) | Elmore half (ns) | STA wire (ns) | local 误差 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `wire48316` | `buf_16` | `net48176` | 1.3701 | 1.0695 | 3.9666 | 3.7109 | 4.4766 | -11.4% |
| `place39582` | `buf_12` | `net39442` | 1.2776 | 0.8201 | 5.3104 | 4.0172 | 4.0947 | +29.7% |
| `place40628` | `buf_4` | `net40488` | 0.1895 | 0.0482 | 0.2064 | 0.1715 | 0.1954 | +5.6% |
| `wire58985` | `buf_2` | `net58845` | 0.1733 | 0.0923 | 0.0309 | 0.0314 | 0.0502 | -38.4% |
| `place40097` | `buf_4` | `net39957` | 0.0177 | 0.0018 | 0.0022 | 0.0020 | 0.0051 | -57.1% |
| `wire58971` | `buf_6` | `net58831` | 0.0247 | 0.0118 | 0.0018 | 0.0022 | 0.0039 | -54.3% |
| `wire58973` | `buf_6` | `net58833` | 0.0254 | 0.0215 | 0.0004 | 0.0018 | 0.0037 | -89.4% |
| `wire58979` | `clkbuf_2` | `net58839` | 0.0211 | 0.0129 | 0.0009 | 0.0020 | 0.0035 | -73.9% |

- 全部 43 个数据阶段输出 net 的 Elmore/STA wire 对照在 `gpu/evidence/handcalc/elmore-vs-spef.csv`；上表按 STA wire delay 取最大的 8 条非零 net。最长的两条是 q2 内部 `net48176`（STA 4.4766 ns，Elmore local 3.9666 ns，−11.4%；half 3.7109 ns）和 `net39442`（STA 4.0947 ns，Elmore local 5.3104 ns，+29.7%；half 4.0172 ns，−1.9%）。
- 偏差来源：SPEF 中这两条长 net 的 coupling cap 分别占 D_NET 的约 78% 和 64%，OpenSTA/OpenRCX 的耦合处理与单边 Elmore 假设不同；Elmore 为抽象 RC 树一阶矩，未含 slew 传播和耦合 Miller 效应。短 net（<0.2 ns）误差更大是因为 Elmore 只有 ps 量级，STA 的负载/门限/耦合细节占比高；长 net 量级和趋势一致。

### 4.3 B1.3 功耗手算（αCV²f vs 功耗报告）

方法：对冻结 p1-seed01 门级 SAIF（窗口 0.00108003 s，总 toggles 6,838,599,456）逐 net 取 SAIF `TC`，乘 `0.5*(C_SPEF_D_NET + ΣC_in_load_liberty)*V² / T_window`（`V=1.8 V`；`C_SPEF_D_NET` 为 SPEF `*D_NET` 总电容，包含 SPEF 中记录的 coupling cap，未做额外耦合拆分；JSON/CSV 中另列仅 D_NET 不含 Liberty pin cap 的结果，全芯片 wire-only 合计 129.5307 mW；完整公式/每模块匹配率见 `gpu/evidence/handcalc/power-abcvf.json`）。

| 模块 | 手算 wire+pin (mW) | 功耗报告 (mW) | 手算/报告 | SPEF cap 匹配率 | 匹配 pin-cap net 数 |
|---|---:|---:|---:|---:|---:|
| top (switching component) | 0.4191 | 0.5984 | 70.05% | 4.9% | 236/9178 |
| q0 (dynamic total) | 91.8601 | 409.4771 | 22.43% | 99.2% | 147841/150240 |
| q1 (dynamic total) | 53.4589 | 256.9593 | 20.80% | 97.4% | 99784/104830 |
| q2 (dynamic total) | 90.9777 | 413.6356 | 21.99% | 98.8% | 98165/98940 |
| q3 (dynamic total) | 36.7828 | 182.7344 | 20.13% | 95.9% | 77193/83387 |
| **合计** | **273.4986** | **1263.1804** | **21.65%** | — | — |

- 对照与偏差：全芯片动态功耗报告 1263.180 mW，手算 wire+pin 仅 273.499 mW（21.65%）；主要缺口是标准单元 **internal power**（短路/内部节点充电）与未接入 SAIF 的边界 net。top 报告给出 internal=0.2296 mW、switching=0.5984 mW，手算 top wire+pin=0.4191 mW，占 top switching 的 70.05%；top 匹配 cap 只有 4.9%（block 为 95.9–99.2%），说明 top 边界 net 需要完整端口/宏 pin 活动才能补全。
- 手算结论用于量级/翻转率来源核对，不声称替代 OpenROAD 功耗报告；功耗报告原始数据在 `gpu/assets/power/completion.json`（含 30 条 records、每 seed 的 input/activity SHA）与 `gpu/assets/power/p1-seed01/power.rpt.gz`。

### 4.4 B1.4 偏差解释（差多少、差在哪、数据支持）

- 逻辑努力对 STA cell：Σd_LE 5.257 ns vs ΣSTA cell 11.172 ns，平均绝对误差 33.1%，38/43 级在 ±50% 内。差在输入 slew 与库非线性：本路径 `slew_in` 范围 20.5 ps–8.908 ns，而手算在 10 ps 理想 step 下标定；最大两个偏差是 `mux4_2`（input slew 8.908 ns，LE 0.354 vs STA 2.997 ns，-88.2%）和 `nand2_1`（input slew 8.146 ns，LE 0.038 vs STA 1.318 ns，-97.2%），两者都在两条巨大 RC 长 net（4.4766/4.0947 ns）之后。
- 长线 Elmore 对 STA wire：最长 `net48176` −11.4%（local）/ −17.1%（half），`net39442` +29.7%（local）/ −1.9%（half）；差异来自 SPEF coupling cap 处理（78%/64% cap 为 coupling）和 Elmore 一阶近似。
- 功耗 αCV²f 对报告：全芯片手算 wire+pin 仅 21.65% 动态功耗；top 手算占 top switching 70.05%，缺口对应 top internal 0.2296 mW、未匹配 top 边界 net，以及 block 标准单元 internal power。
- 结论：三个手算模型都在正确的量级与趋势上，但分别系统性漏掉/近似了 slew、coupling 与 cell internal power；这是模型与工具偏差的定量来源，而不是用拟合系数掩盖。

### 4.5 C1 格式/配置变体实验（推导+验证）

实验文件：`gpu/evidence/handcalc/format-variants.json`，脚本 `gpu/analysis/scripts/format_variant_study.py`。在冻结 330 条 P3 输入镜像（SHA-256 `baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6`）上，标准 host 模型对 250 条 OK 记录的 BF16 输出逐位匹配 golden（250/250）。
- 变体 `sat8`：保持 Q5.11 位宽和代码，只把 Q5.11 饱和范围从 [-16,16) 收紧为 [-8,8)（阈值 16384/16383）。先从实际输入/scale 预测：15680 次 g/u 转换中有 2560 次落入 8–16 区间而会被新阈值截断，涉及 40 条记录；实测最终 BF16 输出变化 0/7840 位（0 条记录），仍 250/250 匹配 golden。结论：中间 Q5.11 范围收紧确实触发饱和，但被下游 SiLU/Q22/INT8 饱和和这些特殊输入（cancellation/int8 边界）掩盖；说明仅看中间范围预测最终输出会过度悲观，也验证了完整路径仿真的必要性。
- 变体 `round_trunc`：把 Q5.11/Q22 除法舍入的 RNE 增量去掉（朝零截断）。实测 190/250 条 OK 记录输出改变、4922/7840 位改变；说明舍入规则是输出正确性的硬约束，支持必须保持 exact RNE 的设计选择。

## 5. 设计取舍、预注册预测与实测对照（B2 / B4.3）

### 5.1 B2.1/B2.2 P2 预注册预测 vs 实测

- **B2.1 先预测**：P2 预测在修改任何 P2 代码之前单独提交 `73dc085`，文件 `gpu/optimizations/p2-gpu-fast-numeric/PREDICTION.md` / `prediction.json`（SHA-256 `0205ceaf70a941778d08f11b2c751785db68d9f72430610468de7ba093a33950`）；基线取冻结 `gpu/assets/data/records/gpu.jsonl`（SHA-256 `bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee`）与同一重建边界 `project-banked.v`（SHA-256 `bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`）。预测式：对 valid 记录 `Δcycles = 10.71 × (35×N_q5 + 20×N_exp)`，`N_q5=rows×n`、`N_exp=2×rows×(n−1)`，error 记录 `Δ=0`；预测全 340 geomean **1.01812×**、260 OK **1.02376×**、min/max 1.00000×/1.03756×；例：P2-MINI-04 150,459→146,871 cycles（1.02443×），P2-MINI-05 192,016→186,018（1.03224×），P2-MINI-34 357,439→345,444（1.03472×）。
- **B2.2 再实测对照**：补丁 `0003-p2-gpu-fast-numeric.patch`（SHA `738fcb8d653af2a4f83b10b57e8c2a753abcfdcadb0f07870584cc5f5394cf5f`）在父源 `9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9` 上实现并重建（work `2beeff297784…`；input image `d56e95aa…70ec`，functional `38cdefdc…5d14`）；340 条×classes 0/4/7 共 1020 runs 全部 complete，`mismatches=0`、`class_drift=0`，输出逐位匹配冻结 baseline 与 golden。并排汇总：

| 指标 | 预注册预测 | 实测 | 偏差（实测/预测） |
|---|---:|---:|---:|
| 全 340 geomean speedup | 1.01812× | **1.10855×** | ×1.08882 |
| 260 OK geomean speedup | 1.02376× | **1.13838×** | ×1.11196 |
| 最小 / 最大 speedup | 1.00000× / 1.03756× | 1.01603× / 1.23336× | — |
| 总节省指令数（340 条） | 93,450 | **490,160** | ×5.245 |
| valid 记录 cycles/instruction 转移比 | 10.71 | 中位数 10.687，总 10.649（范围 10.31–13.01） | 模型吻合 |
| error 80 条 geomean speedup | 1.00000× | **1.01688×**（总省 36,420 cycles，总指令变化 −10） | 代码布局偏移 |

全 34 case 逐 case 预测 vs 实测（完整表与 seed/input SHA 见 `results/comparison.json`、`comparison.md`、`metrics.csv`）：

| case | status | baseline→opt cycles | 实测 speedup | 预测 speedup | baseline→opt instr | 省指令（预测） |
|---|---|---:|---:|---:|---:|---:|
| P2-MINI-01 minimum | OK | 108,306.3→104,677.9 | 1.03474× | 1.00348× | 9,251.9→8,972.9 | 279.0 (35.0) |
| P2-MINI-02 two-splits | OK | 125,600.7→117,655.7 | 1.06757× | 1.00947× | 10,849.8→10,143.8 | 706.0 (110.0) |
| P2-MINI-03 full-page | OK | 138,233.4→123,749.6 | 1.11706× | 1.02056× | 12,024.6→10,689.0 | 1335.6 (260.0) |
| P2-MINI-04 unequal-splits | OK | 153,614.6→134,752.2 | 1.14000× | 1.02392× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-05 four-splits | OK | 194,007.4→162,807.6 | 1.19166× | 1.03190× | 17,256.1→14,274.5 | 2981.6 (560.0) |
| P2-MINI-06 late-maximum | OK | 155,266.2→136,520.2 | 1.13732× | 1.02366× | 13,605.7→11,849.7 | 1756.0 (335.0) |
| P2-MINI-07 exp-clamp | OK | 150,961.8→132,191.8 | 1.14237× | 1.02440× | 13,197.1→11,441.1 | 1756.0 (335.0) |
| P2-MINI-08 arrival-order | OK | 194,007.4→162,807.6 | 1.19166× | 1.03190× | 17,256.1→14,274.5 | 2981.6 (560.0) |
| P2-MINI-09 shuffled-pages | OK | 153,614.6→134,752.2 | 1.14000× | 1.02392× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-10 poison-padding | OK | 153,614.6→134,752.2 | 1.14000× | 1.02392× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-11 bad-length | BAD_LENGTH | 26,689.0→26,224.0 | 1.01773× | 1.00000× | 1,706.0→1,707.0 | -1.0 (0.0) |
| P2-MINI-12 bad-split | BAD_DESCRIPTOR | 27,216.0→26,764.0 | 1.01689× | 1.00000× | 1,749.0→1,749.0 | 0.0 (0.0) |
| P2-MINI-13 all-zero | OK | 99,120.0→80,366.0 | 1.23336× | 1.03756× | 8,257.0→6,501.0 | 1756.0 (335.0) |
| P2-MINI-14 int8-min | OK | 170,776.0→152,022.0 | 1.12336× | 1.02146× | 15,081.0→13,325.0 | 1756.0 (335.0) |
| P2-MINI-15 int8-max | OK | 170,776.0→152,022.0 | 1.12336× | 1.02146× | 15,081.0→13,325.0 | 1756.0 (335.0) |
| P2-MINI-16 alternating | OK | 170,776.0→152,022.0 | 1.12336× | 1.02146× | 15,081.0→13,325.0 | 1756.0 (335.0) |
| P2-MINI-17 scale-min | OK | 157,641.2→133,764.2 | 1.17860× | 1.02330× | 13,816.5→11,568.7 | 2247.8 (335.0) |
| P2-MINI-18 scale-max | OK | 139,172.4→131,208.6 | 1.06083× | 1.02652× | 12,101.4→11,345.4 | 756.0 (335.0) |
| P2-MINI-19 rne-positive-even | OK | 154,248.6→135,386.2 | 1.13935× | 1.02382× | 13,497.5→11,733.5 | 1764.0 (335.0) |
| P2-MINI-20 rne-positive-odd | OK | 154,258.6→135,396.2 | 1.13934× | 1.02382× | 13,498.5→11,734.5 | 1764.0 (335.0) |
| P2-MINI-21 rne-negative-even | OK | 154,248.6→135,386.2 | 1.13935× | 1.02382× | 13,497.5→11,733.5 | 1764.0 (335.0) |
| P2-MINI-22 rne-negative-odd | OK | 154,258.6→135,396.2 | 1.13934× | 1.02382× | 13,498.5→11,734.5 | 1764.0 (335.0) |
| P2-MINI-23 saturate-min | OK | 153,872.6→135,010.2 | 1.13974× | 1.02388× | 13,461.5→11,697.5 | 1764.0 (335.0) |
| P2-MINI-24 saturate-max | OK | 153,872.6→135,010.2 | 1.13974× | 1.02388× | 13,461.5→11,697.5 | 1764.0 (335.0) |
| P2-MINI-25 scale-zero | NUMERIC_ERROR | 27,492.0→27,040.0 | 1.01672× | 1.00000× | 1,766.0→1,766.0 | 0.0 (0.0) |
| P2-MINI-26 scale-negative | NUMERIC_ERROR | 27,492.0→27,040.0 | 1.01672× | 1.00000× | 1,766.0→1,766.0 | 0.0 (0.0) |
| P2-MINI-27 scale-nan | NUMERIC_ERROR | 27,492.0→27,040.0 | 1.01672× | 1.00000× | 1,766.0→1,766.0 | 0.0 (0.0) |
| P2-MINI-28 scale-positive-inf | NUMERIC_ERROR | 27,564.0→27,090.0 | 1.01750× | 1.00000× | 1,770.0→1,770.0 | 0.0 (0.0) |
| P2-MINI-29 scale-negative-inf | NUMERIC_ERROR | 27,492.0→27,040.0 | 1.01672× | 1.00000× | 1,766.0→1,766.0 | 0.0 (0.0) |
| P2-MINI-30 dma-error | BUS_ERROR | 28,078.0→27,635.0 | 1.01603× | 1.00000× | 1,810.0→1,810.0 | 0.0 (0.0) |
| P2-MINI-31 backpressure | OK | 154,283.7→134,752.2 | 1.14497× | 1.02381× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-32 response-hold | OK | 153,606.6→134,752.2 | 1.13994× | 1.02392× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-33 reset-recovery | OK | 153,599.6→134,752.2 | 1.13989× | 1.02392× | 13,440.5→11,676.5 | 1764.0 (335.0) |
| P2-MINI-34 two-query-maximum | OK | 357,209.6→295,043.4 | 1.21071× | 1.03475× | 32,680.4→26,655.0 | 6025.4 (1120.0) |

- **为什么差、差在哪（B2.2/C.4）**：预测的 10.71 cycles/instruction 转移比与实测吻合（valid 260 条总省 5,219,907 cycles / 490,170 条指令 = 10.649，逐记录中位数 10.687，范围 10.31–13.01）；偏差几乎全部来自**少估了实际节省的指令数**（预测合计 93,450 vs 实测 490,160，实测是预测的 5.245×）。预测未改动；下面用事后诊断变体（仅用于解释，不参与改预测）量化来源；`results/posthoc-ablation.json` 中 10 条代表 ordinal 的 3 个变体全部 complete、逐位匹配 golden 与最终 P2 输出：

| ordinal | case | status | N_q5/N_exp | final 省 cycles/instr | A q5-only 省 cycles/instr | B um-only 省 cycles/instr | C exp+baseline-rne 省 cycles/instr |
|---:|---|---|---|---:|---:|---:|---:|
| 330 | P2-MINI-01 | OK | 1/0 | 3,630/279 | 3,124/266 | 1,315/93 | 3,277/269 |
| 340 | P2-MINI-02 | OK | 2/2 | 7,945/706 | 6,313/579 | 2,733/241 | 7,531/687 |
| 350 | P2-MINI-03 | OK | 4/6 | 14,510/1,339 | 10,984/1,012 | 5,857/561 | 15,157/1,390 |
| 360 | P2-MINI-04 | OK | 5/8 | 18,863/1,765 | 14,197/1,325 | 7,323/709 | 19,459/1,808 |
| 370 | P2-MINI-05 | OK | 8/14 | 31,207/2,982 | 23,275/2,202 | 11,835/1,178 | 32,006/3,029 |
| 450 | P2-MINI-13 | OK | 5/8 | 18,754/1,756 | 14,244/1,325 | 7,209/697 | 19,388/1,800 |
| 490 | P2-MINI-17 | OK | 5/8 | 23,875/2,248 | 19,349/1,818 | 7,664/747 | 24,496/2,292 |
| 500 | P2-MINI-18 | OK | 5/8 | 7,965/756 | 3,431/326 | 6,303/607 | 8,571/800 |
| 570 | P2-MINI-25 | NUMERIC_ERROR | 0/0 | 452/0 | 205/1 | 216/0 | 241/0 |
| 990 | P2-MINI-34 | OK | 16/28 | 62,226/6,028 | 46,867/4,471 | 23,185/2,358 | 64,031/6,126 |

- **Q5.11 转换**：基线 `course_gpu_int32_scale_to_q5_11` 是 `noinline,optnone`，内部再调用 `gpu_signed_magnitude_i64` 与 `gpu_round_even_u64`（均 `noinline,optnone`）。变体 A（仅换 Q5.11）实测典型每条转换省 ~253–289 条指令（ordinal 330 单次转换省 266 条，而预测只给 35 条；ordinal 370 8 次省 2,202 条 ≈275/次；ordinal 990 16 次省 4,471 条 ≈279/次）；随 scale 指数分支变化（scale-min ordinal 490：1,818/5≈364/次；scale-max ordinal 500：326/5≈65/次，因为 `shift>=0` 路径跳过 round helper）。这约是预测 35 条/次的 7–8 倍。
- **指数 helper**：基线 `course_gpu_exp_neg_q15` → `gpu_round_q11_to_q6` → `gpu_signed_magnitude_i32` 是三层 `noinline,optnone` 调用链。`C − A` 在每个代表 case 上给出 54–63 条/次（ordinal 370：(3,029−2,202)/14≈59；ordinal 990：(6,126−4,471)/28≈59），约是预测 20 条/次的 3 倍。
- **固定移位 RNE 不是偏差来源**：final 与变体 C（仅 RNE 改回基线 `rne(...,32768)`）相比，n=5–8/16 的 case 上 C 反而少 44–98 条指令、少 600–1,800 cycles（约快 0.4–0.7%），ordinal 330/340 上 final 仅好 10–19 条；整体中性偏负，说明预测对 RNE 记 0 条是合理的。
- **error 路径的 1.6% 偏差**：80 条 error 记录不执行 P2 fast loop，实测 geomean 1.01688× 但总指令变化仅 −10；事后变体在 ordinal 570 上 cycles 27,040（final）至 27,287（A/B/C 变体）不等，基线 27,492，跨代码布局相差约 1%，说明这是代码布局/icache 对齐偏移（与 P3 运行中未改 P1/P2 分支约 0.6%、error 路径约 1.7% 的布局效应一致）。
- 结论与教训：P3 标定来的 cycles/instruction 比值可迁移；但“每条 helper 省多少指令”不能凭保守常数拍脑袋，必须按实际 `noinline,optnone` 调用链层数和分支（含 `gpu_round_even_u64` 的 scale 相关循环）估算。若换到不同编译器/内联策略或不同 scale 分布，节省量会变化。

### 5.2 B2.3 方案取舍（速度、面积、功耗）

| 方案 | 速度证据 | 硬件面积 | 功耗/能耗 | 代价与取舍 |
|---|---|---|---|---|
| 基线（不优化） | 1.000× 参考 | 基线 | 冻结 release 报告（同一硬件：p1-seed01 全芯片动态 1263.180 mW，手算 wire+pin 273.499 mW） | `noinline,optnone` helper 链慢 |
| **P2 final**（本次补丁） | 全 340×3 RTL：全 340 **1.10855×**，260 OK **1.13838×**，min 1.01603×/max 1.23336×；共省 490,160 条指令 | **不变**（software-only，硬件 RTL/netlist/时钟未改） | **没有测**（优化后门级动态功耗/能耗未测；现有 3 条代表门级回放早于补丁 0003） | 设备代码/布局变化造成约 1.7% error 路径布局偏移；固定移位 RNE 在部分 case 略慢于基线 `rne` 常量折叠 |
| P2 变体 A（q5-only） | 仅 post-hoc 10 条代表 ordinal：ordinal 370 省 2,202 instr/23,275 cycles（final 2,982/31,207），ordinal 990 省 4,471/46,867（final 6,028/62,226）；无全 340 测量 | 不变 | **没有测** | 更简单子集，但保留 exp/update/merge helper 链，收益低于 final |
| P2 变体 C（fast Q5.11+inline exp+baseline `rne(...,32768)`） | 仅 post-hoc 10 条代表 ordinal：n=5–8/16 的 case 比 final 少 44–98 instr、少 600–1,800 cycles（约快 0.4–0.7%）；330/340 略慢 | 不变 | **没有测** | 更简单且略快，但属于预测/实测之后的改动且未跑全 340×3，保留为后续候选，不冒充最终结果 |
| P3 packed-loads/hoisted-x 变体（ordinal 670） | 165,679 cycles vs numeric-only final 148,753（慢 11.4%，已舍弃） | 不变 | **没有测** | 访存/指令更多，无收益 |
| P3 power-of-two fast-path 消融（ordinal 670） | 关 Q5 pow2：163,456（慢 9.9%）；关 Q22 pow2：148,887（+0.1%，中性） | 不变 | **没有测** | Q5 pow2 路径值得保留，Q22 pow2 中性 |

- 面积/物理：以上优化全是设备端标量软件改动，硬件逻辑面积不变；P3/P2 的 D.2 父版本取冻结 release 物理 PASS（`gpu/assets/data/summary/physical.json`），独立未闭合的 10000 µm v3 重签核仍为 HOLD，不作为软件优化的硬件签核；P2 新补丁没有新的门级全量/单条回放，门级代表 3 条记录早于 0003。
- **尚未完成/边界**：Nano 单题（`嗨`）在最终重建边界 `77865a9f…c938964d` 的布线后网表 token 已零失配复现（A3.5 所需 RTL+网表 token 记录具备；其余 11 题未逐题做门级）；GPU 算子全 1000+1000 门级矩阵已完成（0 mismatch/0 race，见 `results/gate-matrix.json`），GPU D.2 的 RTL+布线后网表全量证据已具备；CPU 布线后网表全量 1000 题矩阵仍未完成（A2 四处矩阵仍不能宣称全满）；A4.1 的顶层入口 `setup_and_reproduce.sh` 会在基础工具缺失时调用上游 `gpu/sources/scripts/install_and_run_p1_p4.sh --phase setup --yes` 再跑 `reproduce_all_evidence.sh`，但 GPU 专用 Vortex/chipStar/OpenSTA/v3 资产的从零安装尚未在干净机器验证，本轮已在准备 WSL 环境实跑 `SKIP_GPU=1 bash setup_and_reproduce.sh`；GPU 侧另提供 `reproduce_gpu_all.sh` / `reproduce_gpu_evidence.sh` 与 P2/P3/Nano 构建/运行脚本。开放问题的 GPU RTL 回答已记录但其原文是模板回退句，不能声称模型会算 √5。

### 5.3 实验控制与测量边界（C3）

- 主对比：P3-only 工作树 1000 条、P2 340 条与最终 P3+P2 源单次全 1000 条（`full1000-metrics.json`）均在同一重建 release 边界（`bf9002ed…fa03`）、同一冻结 1000 条输入/种子、同一 10 ns 时钟上逐条执行并逐位比较 baseline/golden；P2 provenance 绑定预测/补丁/父源/最终源/build/input/functional SHA。消融变体在较早同一 `ae31…` 边界上对比（相对效果可比，绝对值差已声明）；P1/P2 源码路径未变但编译器/代码布局变化产生的偏移（P3-only 对 P1/P2 约 +0.6%，最终 build 对 P1 约 +3.2% 内联/代码生成收益）被单独标明；基线冻结值在边界上 4 个采样 ordinal 精确复现。测量只采用 Vortex mapped-core RTL 的 `cycles/instructions` 与 MPM 计数器，排除 host 耗时/功能模拟器。P2 事后诊断只覆盖 10 条代表 ordinal，不是全 340；现有 3 条门级代表记录不能当作全量门级通过。

### 5.4 C.2 瓶颈定位与预测闭环

- 硬件关键路径（与软件优化分开）：v3 全芯片 setup 最差路径 q2 icache SRAM `dout1[15]` → capture flop D，43 级 data path，arrival 37.149 ns、required 17.847 ns、slack **-19.302 ns**（hold −1.511 ns），所以 v3 100 MHz 重签核仍是 HOLD；冻结 release 物理 PASS（setup +0.090 ns、hold +0.178 ns）是 P3/P2 软件优化的硬件父版本。P2/P3 只改设备端标量 kernel，不改变这条硬件关键路径，二者不能混算。
- 软件 kernel 瓶颈：基线 GPU helper 是 `noinline,optnone` 链——P3 每次 Q5.11/Q22 转换、SiLU 调用都跨多层 noinline helper；P2 每次 score Q5.11 转换同样跨 `course_gpu_int32_scale_to_q5_11 → gpu_signed_magnitude_i64/gpu_round_even_u64`，exp 跨 `course_gpu_exp_neg_q15 → gpu_round_q11_to_q6 → gpu_signed_magnitude_i32`。最终源 1000 条实测 P1/P2/P3 平均 cycles 与 instructions 显著下降：P1 111,886.0→107,369.8 cycles、9,542.3→9,218.7 instr（1.03856×），P2 129,366.6→113,906.8 cycles、11,211.7→9,770.0 instr（1.10855×），P3 298,378.2→125,535.0 cycles、27,002.8→10,932.9 instr（1.97931×）。
- 预测闭环：P3 消融（ordinal 670）关 Q5 pow2 shift / Q22 pow2 shift / packed loads 都实测变慢或中性（`ablations.json`）；P2 在改代码前写公式 `Δcycles = 10.71×(35×N_q5+20×N_exp)` 预测 1.01812×，实测 1.10855×（全 340）/1.13838×（260 OK）；实测 cycles/instruction 转移比中位数 10.687（预测 10.71，吻合），偏差定位到实际 helper 指令节省 5.245×；事后变体 A/B/C 进一步把大头定位到 Q5.11 helper（典型 253–289 instr/转换）和 exp helper（约 59 instr/次），而不是固定移位 RNE 或代码布局。该链条满足 C.2 “用周期和关键路径指出时间花在哪里 → 据此预测改动能快多少 → 实测核对”。

### 5.5 C.4 反思与迁移（失效边界与可验证预测）

- 手算/预测模型失效处（已量化）：B1.1 逻辑努力对 STA cell 平均绝对误差 33.12%（输入 slew 20.5 ps–8.908 ns 与 10 ps 标定假设失配）；B1.2 Elmore 对长线 STA wire 偏差 −11.4%/+29.7%（SPEF coupling cap 占 78%/64%，Elmore 一阶模型未含耦合 Miller/slew）；B1.3 αCV²f 仅覆盖动态功耗的 21.65%（手算 273.499 mW vs 报告 1263.180 mW，缺口约 990 mW，主要漏标准单元 internal power 与未匹配的边界 net）；P2 预注册预测的 10.71 cycles/instr 比值正确，但 35/20 条/次保守常数低估了真实三层 noinline helper 链与 scale 相关循环，实测指令节省是预测的 5.245×。
- 迁移条件与可验证预测：
  1. **编译器/内联策略迁移（已做实验并修正预测）**：先预测若启用 `COURSE_PROMOTION_RUNTIME_INLINE=1` 把 helper 内联，基线 helper 成本消失，P2 的 340 条 geomean 增益应从 1.10855× 坍缩到接近 1.0×（0.2–1% 分支/布局差）。实测在 boundary 上 ordinal 330：P2 final inline 109,140 cycles / 9,382 instr，原始源 inline 112,572 cycles / 9,681 instr，仍有 **1.03145×** 增益——原预测过强/被证伪；原因是 `platform_full.cu` 中 `gpu_signed_magnitude_i32/i64`、`popcount` 仍硬编码 `__attribute__((noinline,optnone))`，该宏只改 `COURSE_GPU_FIXED_ATTR` 包装层，基线链仍跨 noinline 子调用，P2 仍能移除它。修正后的可验证条件：必须同时内联这些硬编码 noinline 子 helper（或比较全内联基线与全内联 fast path）才应看到增益坍缩；数据见 `results/inline-transfer-study.json`。反向地，本最终 build 中 P1 源码未改却因新增 P2 代码触发编译器内联/代码生成变化，P1 mean instructions 9,542.3→9,218.7、geomean 1.00680→1.03856×，同样说明收益对编译器内联决定敏感，必须实测。
  2. **输入/scale 分布迁移**：P2 的 Q5.11 转换节省随 scale 指数分支变化（变体 A 实测 ordinal 490 scale-min 约 364 instr/次，ordinal 500 scale-max 仅约 65 instr/次，典型 ~265–289）；预测若全部样本取 scale-max（`shift>=0` 跳过 `gpu_round_even_u64`）则 P2 的 340 条 geomean 增益会明显小于 1.10855×，若全取 scale-min 则更大；可用构造的 scale 变体集跑同一 340 条矩阵验证。
  3. **工艺/电压/温度迁移**：v3 全芯片 STA 在 sky130 tt/1.8 V/25 °C 下 setup −19.302 ns、hold −1.511 ns（HOLD）；若换更慢工艺角/更低电压/更高温度，cell 与 wire 延时按 NLDM/RC 增大，本手算与 STA 偏差的主要来源（慢 slew 的 mux4/nand2、coupling 长线、internal power）仍成立，且 10 ns 裕量会更差；预测换 faster corner 只能缩小不会消除逻辑努力在慢 slew 下的失配，可用同一 SPEF/Liberty 重跑 OpenSTA 另角验证；本轮不据此声称新工艺签核。
  4. **功耗/能耗迁移**：硬件网表不变时冻结 release 功耗报告仍是同一硬件基线；优化 kernel 的动态功耗/能耗本轮**没有测**，预测若用优化后 trace 做门级 SAIF/功耗回放，开关功耗大致随 cycles/instructions 下降（P2 notes 与最终 1000 条总 D-cache/DMA 流量已降 18.5%/6.9%），但标准单元 internal power 与宏端口活动需实测确认；该预测未写成已测结论。
- 这些迁移预测都给出可验证实验（改编译标志、构造 scale 分布、另一工艺角 STA、优化 trace 功耗回放），不把 P3/P2 的具体百分比外推到未测条件。

## 6. 时序方程与正确性论证（B3.1 / B3.3）

- B3.1 时序方程（`fullchip-sta-v3/fullchip.rpt` 第 1 条路径；`handcalc/sta-fields/sta-fields.rpt`）：data arrival = **37.149 ns**，data required = **17.847 ns**，setup slack = required − arrival = 17.847 − 37.149 = **-19.302 ns**（VIOLATED）。required 由 capture clock 18.148 ns − setup 0.301 ns = 17.847 ns；arrival 由 launch macro clk1（14.369 ns）+ macro clk→dout 2.724 ns + 43 级 data path 20.058 ns 组成，逐级 4 位小数累加为 37.150 ns（报告 3 位显示 37.149 ns，差 0.001 ns 为舍入）。
- B3.3 正确性论证：golden 标准答案来自 `gpu/assets/data/records/gpu.jsonl` 绑定的 golden `vectors.jsonl`（SHA-256 `b96fc48d…8b974`），逐位 `output_bits` 与 golden 比较；RTL 1000/1000 `mismatches=[]`；host 等价 16,501,000 次 0 失败；门级代表 3 条 0 mismatch/0 race。舍入/饱和等价关系（Q5.11/Q22 幂等 shift+RNE、饱和阈值 `128*significand`、32-bit divu 精确条件、SiLU/BF16 原 helper 不变）见 `design.md` 的 Correctness argument 一节。

## 7. Nano 回答原因解释与运行记录（A3.1–A3.4）

- 训练数据/模型形态（`gpu/assets/data/nano/model-card.json`、`gpu/sources/scripts/train_student_mini_nano.py` `DOMAINS`/`dataset()`）：这是 1 layer、hidden 16、1 head、vocab 256、context 32、11,344 个 int8 参数的字符级小模型；训练集只有 718 条经过前后缀增广的样本，验证 8 条、测试 12 条，只有 4 个领域（greeting/identity/weather/arithmetic），每个领域 12 个固定问法共用**同一个固定答案字符串**（例如 greeting→“你好！”，identity→“我是小助手。”，weather→“我无法获知实时天气。”，arithmetic→“等于二。”）。
- 因此冻结测试中的 12 题输出来自词表/训练模板记忆与 11,344 参数的受限拟合：它学到的是短问法到领域答案的映射和字符序列，不具备通用世界知识或任意算术能力。天气题“今天天气怎么样？”在测试集，但训练集中有 12 个同类天气问法全部标为“我无法获知实时天气。”，模型输出该诚实回退；这解释的是“为什么这样回答”，不是运行时查询天气。
- **开放问题 GPU RTL 记录**（`根号5等于几？`，prompt 10 tokens，不是 12 道冻结题之一）：用部署 `ptq.npz` 生成 input-only image（host 参考可复现冻结 12/12 golden；见 `tools/export_native_open_image.py`），复用 length-10 baseline/optimized kernel 在 mapped-core RTL 上各运行一次；baseline/optimized 输出 token 相同且与 host 参考一致：`[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`，原文为“**我无法获知实时天气。**”；baseline 17,670,867 → optimized 13,945,062 cycles（1.2672×）。该回答是模型把训练中天气类固定回退句套到域外算术题上的答非所问，**不是**正确 √5 计算，也不是编造实时天气事实；按原文如实报告（A3.2/A3.3/A3.4），不把它写成“会算根号”。
- **额外开放问题 GPU RTL 探针**：`你好吗？`→“你好！”（7,380,024→5,519,846 cycles，1.3370×，golden 一致=True）；`你是谁`→“我是小助手。”（9,795,404→7,566,365 cycles，1.2946×，golden 一致=True）；`3+4是多少？`→“我无法获知实时天气。”（17,681,961→13,955,854 cycles，1.2670×，golden 一致=True）。其中问候/身份改写可合理回答“你好！”/“我是小助手。”，而 `3+4是多少？` 与 `根号5等于几？` 均落回天气模板句——证明模型只在模板附近±小改写上合理，不具备域外算术能力；全部原文如实记录（`native-metrics.json` `extra_open_probes`）。
- **12 道冻结题 GPU RTL 全量**（baseline+optimized，共 24 runs 全部 complete 且 token 与 golden 逐 token 一致；`results/native-metrics.json`、`native-provenance.json`）：

| # | 问题 | prompt tokens | 输出 tokens | Baseline cycles | Optimized cycles | Speedup | golden 一致 |
|---:|---|---:|---:|---:|---:|---:|---|
| 0 | 你好呀 | 6 | 4 | 6,695,349 | 5,022,342 | 1.33311× | yes |
| 1 | 早上好 | 6 | 4 | 6,683,504 | 5,008,115 | 1.33453× | yes |
| 2 | 嗨 | 4 | 4 | 5,376,194 | 4,074,626 | 1.31943× | yes |
| 3 | 你叫什么 | 7 | 7 | 10,567,226 | 8,153,644 | 1.29601× | yes |
| 4 | 你是谁呀 | 7 | 7 | 10,559,509 | 8,147,883 | 1.29598× | yes |
| 5 | 介绍自己 | 7 | 7 | 10,563,698 | 8,151,893 | 1.29586× | yes |
| 6 | 今天天气怎么样？ | 11 | 11 | 18,498,989 | 14,590,215 | 1.26790× | yes |
| 7 | 今天会下雨吗？ | 10 | 11 | 17,623,368 | 13,896,404 | 1.26820× | yes |
| 8 | 现在冷不冷？ | 9 | 11 | 16,806,831 | 13,274,299 | 1.26612× | yes |
| 9 | 一加一等于几？ | 10 | 5 | 10,481,000 | 7,879,712 | 1.33012× | yes |
| 10 | 1+1是多少？ | 10 | 5 | 10,501,400 | 7,897,763 | 1.32967× | yes |
| 11 | 一加一？ | 7 | 5 | 8,394,731 | 6,354,437 | 1.32108× | yes |

- 汇总：12 题 whole-session geomean **1.30458×**（min 1.26612× / max 1.33453×）；host 等价 1,212/1,212 全字节一致；开放问题 probe 也完成。Nano 布线后网表复现（A3.5）：在最终重建 release 等效边界 `77865a9f…c938964d` 上录制 `嗨` 的完整端口 trace 并在路由后 top+四块网表 replay（`gatesim_eq4`，OpenRAM 同沿读写冲突按 RTL 旧值顺序），checked cycles 4,511,913、mismatched 0、races 0，RTL 转录 token `[23, 52, 109, 4]` 与 golden/native RTL 一致；`results/nano-gate-replay.json`、`gpu/evidence/raw/nano/gate-opt-daf/`、旧边界失败记录 `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/` 与宏冲突根因记录 `gpu/evidence/raw/nano/gate-opt-daf-macro-order/`。其余 11 题未逐题做门级。

## 8. 口径与来源（B4.2 / B4.3）

- 平台/单位：RTL 结果用 cycles（`metrics.json`、`NANO.md`）；host 等价测试用测试次数（16,501,000 / 1,212），不混作 GPU 周期；Nano 100 MHz 换算为 63.54 ms 是由 6,354,437 RTL cycles 推导，并明确不是 host 耗时（`NANO.md`）。物理长度用 µm、时延用 ns、功耗用 mW/W，均在表中写明。
- 引用与改动：冻结 `gpu/assets/...`、`gpu/sources/...` 属于原工作包；新增改动为 `gpu/optimizations/p3-gpu-fast-numeric/patches/0001...`、`0002...`、`gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch`、`gpu/analysis/scripts/` 的手算/报告脚本、`gpu/evidence/raw/` 副本和本报告；未改 CPU 文件。未完成项已在第 2、5、7 节列出。

## 9. 图（B4.1：一图一论点）

![P3 speedup by operator](figures/p3-speedup.svg)

图 1：P3 的 1.976× 几何平均把全 1000 题推到 1.257×；P1/P2 仅有代码布局带来的约 0.6%。

![Ablation at ordinal 670](figures/ablation-670.svg)

图 2：关掉 Q5/Q22 幂等 shift 或采用 packed-load 变体都会使 ordinal 670 周期上升，支持保留 numeric-only 方案。

![Top antenna repair rounds](figures/top-antenna.svg)

图 3：顶层 7 轮 post-route 天线修复把 762 个违反 net 清到 0，且每轮保持 DRC 0。

![Alpha C V^2 f vs power report](figures/power-abcvf.svg)

图 4：按模块 αCV²f 手算（wire+pin）与 OpenROAD 报告对照；手算只覆盖动态功耗的一部分，缺口主要是标准单元 internal power 与未匹配边界 net。

![Logical effort vs STA](figures/logical-effort.svg)

图 5：43 级数据路径的特征化逻辑努力估算对 STA cell delay；38/43 在 ±50% 内，最大偏差集中在两条长 RC 后的慢 slew mux4/nand2。

![P2 predicted vs measured speedup](figures/p2-pred-vs-measured.svg)

图 6：P2 预注册预测 vs 实测（34 case）；所有点都在 y=x 上方，绝大多数 OK 题在 1.14× 附近而预测仅约 1.024×，误差路径因代码布局偏移也约 1.017×；偏差来自少估指令节省而非周期转移比。

## 10. 代码与结果文件

- `gpu/analysis/scripts/build_report.py`：生成本报告；`liberty_effort.py`：Liberty NLDM 特征化逻辑努力；`handcalc.py`：逻辑努力/Elmore；`spef_elmore.py`：SPEF RC 树 Elmore；`power_abcvf.py`：αCV²f 手算；`generate_figures.py`：生成 6 张 SVG；`add_run_provenance.py`：补 seed/input 元数据；`copy_raw_evidence.sh`：收集原始日志副本；`format_variant_study.py`：C1 格式/配置变体 host 实验；`make_p2_prediction.py` / `make_p2_source.py`：P2 预测与源码生成。
- `gpu/optimizations/p2-gpu-fast-numeric/`：`PREDICTION.md`/`prediction.json`（预注册）、`student_mini_scalar_p2.c`、`parent-student_mini_scalar.c`、`patches/0003-p2-gpu-fast-numeric.patch`、`tools/{build_p2_rtl.sh,run_p2_rtl.sh,collect_p2_provenance.py,collect_p2_metrics.py,collect_p2_ablation.py}`、`results/{provenance.json,metrics.json,metrics.csv,comparison.json,comparison.md,posthoc-ablation.json}`、`README.md`。
- `gpu/evidence/handcalc/sta-fields/sta-fields.rpt`：v3 同一 STA 的详细逐级 fields 报告（由 `gpu/analysis/run_sta_fields.sh` 生成）；`gpu/evidence/handcalc/README.md` 记录复现命令和输入哈希。
- 证据文件：`gpu/evidence/raw/SHA256SUMS`、`gpu/evidence/handcalc/logical-effort-vs-sta.{json,csv}`、`elmore-vs-spef.{json,csv}`、`power-abcvf.{json,csv}`、`conditions.json`、`gpu/evidence/GPU-RESIGNOFF-REPORT.md`、`gpu/evidence/top-route-v3.{md,json}`。
- 一键脚本（在已准备好的 GPU WSL 环境中运行，不负责从零安装 GPU 专用工具）：`bash gpu/analysis/reproduce_gpu_all.sh evidence|collect|p2-run|nano-build|nano-run|all`；其中 evidence 等价于 `SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh`，collect 重收 P2 340/full1000 与 Native Nano 12 题/开放问题指标；Nano 12 题工具 `gpu/optimizations/p3-gpu-fast-numeric/tools/{native_build_full12.py,native_run_full12.py,native_collect_full12.py,native_collect_full12_provenance.py,export_native_open_image.py}`；步骤和前置条件见 `gpu/analysis/README.md`。

