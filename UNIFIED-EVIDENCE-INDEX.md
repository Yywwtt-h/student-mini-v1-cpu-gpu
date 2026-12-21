# 统一证据链索引（检查点 → 工作包文件）

所有路径相对本包根目录。`verify_package.py` 会检查下表中的关键文件存在、哈希锚点与结果 JSON 数值；
完整全包哈希见 `PACKAGE-MANIFEST.sha256`，实际校验输出见 `PACKAGE-VERIFICATION.json`。

## A 合规与正确（工作包，40 分）

| 检查点 | 得分 | 主要证据文件（含位置/键） | 关键锚点 / 状态 |
|---|---:|---|---|
| A1.1 数据类型 | 2/2 | `release/SPEC.json` L103–138；`cpu/optimizations/p3-cpu-fast-numeric/software/student_mini_native_nano.c`、`student_mini_scalar.c`；`gpu/optimizations/p3-gpu-fast-numeric/results/host-equiv.txt` | int8/int32/Q5.11/Q1.15/BF16-RNE；16,501,000 comparisons 0 failures |
| A1.2 数值范围 | 2/2 | `cpu/assets/data/golden/vectors.jsonl`；`cpu-1000-gate.json` `cases[].category`；`gpu/.../results/trace-matrix-baseline.json`；`release/SPEC.json` | 类别 360/360/180/100；int8/scale/saturate/splits/topk 边界全测 |
| A1.3 舍入与饱和 | 2/2 | `cpu/submission/report/REPORT.md` A1.3；`cpu-1000-rtl.json`；`cpu-1000-gate.json`；`gpu/evidence/handcalc/format-variants.json` | 双臂 1000/1000 golden；round_trunc 改 4922/7840 位证明 RNE 被检 |
| A1.4 版本绑定 | 2/2 | `release/SPEC.json`；`cpu/submission/results/a1_a2_evidence.json`；`REPORT.md` §1；`GPU-FINAL-REPORT.md` §1/§3；`gpu/evidence/handcalc/conditions.json` | SPEC `d7b8ee7f…`、golden `b96fc48d…`、records cpu `36496672…` / gpu `bfb03b3d…`、liberty `ec0e1067…` 及工具版本 |
| A2.1 基本功能（01–12） | 4/4 | CPU：`cpu/assets/data/records/cpu.jsonl`、`cpu-1000-rtl.json`、`cpu-1000-gate.json`；GPU：`gpu/assets/data/records/gpu.jsonl`、`trace-matrix-baseline.json`、`full1000-metrics.json`、`gate-matrix.json`、`gpu/evidence/raw/gate-matrix/*.ordinals.jsonl.gz` | 四处 × 两平台 × 3 算子全通过，360/360 |
| A2.2 数值边界（13–24） | 4/4 | 同 A2.1 四处矩阵；`vectors.jsonl` RNE/saturate/scale 场景 | 360/360，0 mismatch |
| A2.3 布局与非法输入（25–30） | 4/4 | 同 A2.1 四处矩阵；`bad-*`、`scale-*`、`dma-error` 场景 | 180/180，0 mismatch |
| A2.4 协议与恢复（31+） | 4/4 | 同 A2.1 四处矩阵；`cpu.jsonl` 90 `cpu-protocol-run` + 10 RTL；`gate-matrix.csv` 协议 90 条 | 100/100，0 mismatch / 0 race |
| A3.1 12 道冻结题 CPU | 1/1 | `cpu/assets/data/nano/sessions.json`；`cpu/.../results/host-preflight-12of12.json`；`interactive/results/chat-regression-12of12.txt` | 12/12 PASS、token_match 12 |
| A3.1 12 道冻结题 GPU | 1/1 | `gpu/.../results/native-metrics.json` `summary`；`NANO.md` | 12/12 all_tokens_match=true |
| A3.2 开放问题 CPU | 1/1 | `cpu/.../interactive/results/open-probes-cpu.json` / `.txt` | 5 个开放问法实测；合理/诚实回退 |
| A3.2 开放问题 GPU | 1/1 | `gpu/.../results/native-metrics.json` `open_question`、`extra_open_probes` | 根号5、你好吗、你是谁、3+4 实测记录 |
| A3.3 不编造 CPU | 1/1 | `interactive/results/chat-sqrt5.txt`；`open-probes-cpu.txt` | “我无法获知实时天气。”无虚构事实 |
| A3.3 不编造 GPU | 1/1 | `native-metrics.json` 原文；`NANO.md` L106–115 | 明示模板回退，非编造实时天气 |
| A3.4 讲清原因 CPU | 1/1 | `REPORT.md` A3 L85；`cpu/assets/data/nano/model-card.json` | 11,344 参数、vocab 256、1 layer/head/hidden16、4 训练域 |
| A3.4 讲清原因 GPU | 1/1 | `GPU-FINAL-REPORT.md` §7；`NANO.md` L106–115 | 718 增广样本、4 域固定答案、无通用算术/世界知识 |
| A3.5 真实执行 CPU | 1/1 | `interactive/results/chat-sqrt5.txt`；`cpu/.../final-2026-12-16/sim/verilator-gate-chat-console.txt` | RTL 与最终 A2 网表同 tokens `[67,69,84,97,90,56,71,51,82,8,4]` |
| A3.5 真实执行 GPU | 1/1 | `gpu/.../results/nano-gate-replay.json`；`gpu/evidence/raw/nano/gate-opt-daf/` | 题 `嗨` 4,511,913 checked cycles，0 mismatch/0 race，tokens `[23,52,109,4]` |
| A4.1 环境与命令 | 1/2 | `setup_and_reproduce.sh`；`reproduce_all_evidence.sh`；`cpu/submission/repro/run_cpu_audit.sh`；`REPORT.md` L105；`gpu/analysis/README.md` L26/L63–65 | 已准备 WSL 主机 CPU 侧实跑 rc=0；GPU 资产/干净机器需手工步骤 |
| A4.2 种子与输入 | 2/2 | `cpu.jsonl` 每行 seed/prng/input_sha256；`cpu-1000-{rtl,gate}/provenance.json` + `raw/SHA256SUMS`；GPU `metrics.json`/`full1000-metrics.json`/`gate-matrix.csv`/`native-metrics.json` | 逐记录 seed + input_sha256/image_sha256/trace_sha256 |
| A4.3 原始证据 | 2/2 | `gpu/evidence/raw/SHA256SUMS`（123 文件）；CPU `raw/*_console.log`、`eco_wrapper_sta.log/.rpt`、`ablations-2026-12-17/*.log`、`handcalc/*`、`figures/*` | `sha256sum -c` 全部 OK；结论均有原始日志/数据 |

## B 报告（20 分）

| 检查点 | 得分 | 主要证据文件 | 关键锚点 / 结论 |
|---|---:|---|---|
| B1.1 关键路径手算 | 2/2 | `REPORT.md` B1.1 表；`cpu/submission/results/b1_hand_calculations.json`；`GPU-FINAL-REPORT.md` §4.1 43 级表；`handcalc/logical-effort-vs-sta.csv` | CPU 1.8855 vs 1.7547 ns (+7.46%)；GPU Σd_LE 5.2572 vs ΣSTA 11.1723 ns，MAE 33.12% |
| B1.2 长连线手算 | 2/2 | `REPORT.md` B1.2；`b1_hand_calculations.json` `elmore_net_09842`；`GPU-FINAL-REPORT.md` §4.2；`handcalc/elmore-vs-spef.csv` | CPU full +6.2%/half -32.7%；GPU net48176 -11.4%、net39442 +29.7% |
| B1.3 功耗手算 | 2/2 | `REPORT.md` B1.3；`cpu_power_summary.json`；`GPU-FINAL-REPORT.md` §4.3；`handcalc/power-abcvf.csv` | CPU 48.257 vs 48.253 mW (+0.009%)；GPU 273.499 vs 1263.180 mW (21.65%)；翻转率来自 SAIF TC |
| B1.4 解释偏差 | 2/2 | `REPORT.md` B1.4 表；`GPU-FINAL-REPORT.md` §4.4 | 耦合 72.49%、pin cap -40.2%、internal 71.4%、slew 8.9 ns 致 -88.2%/-97.2%、耦合 78%/64% |
| B2.1 先预测 | 2/2 | `cpu/.../results/ablation-predictions-2026-12-17.md`；`gpu/.../p2.../PREDICTION.md`、`prediction.json` | 日期 2026-12-17；GPU 提交 `73dc085`；预测公式与数值 |
| B2.2 再验证 | 2/2 | `REPORT.md` B2.2 表；`ablations-2026-12-17/README.md`；`GPU-FINAL-REPORT.md` §5.1；`p2.../results/comparison.{md,json}`、`posthoc-ablation.json` | CPU 偏差 +2.0/+19.9/+10.0/+2.9/~0%；GPU 1.01812→1.10855×，指令节省 5.245× |
| B2.3 讲取舍 | 2/2 | `REPORT.md` B2.3 表；`GPU-FINAL-REPORT.md` §5.2 | 五方案/多方案速度/面积/功耗/代价，未测功耗标注 |
| B3.1 时序方程 | 1/1 | `REPORT.md` B3.1；`physical-cpu/a2/results/final-2026-12-16/eco_wrapper_sta_{setup_paths,hold_paths_full}.rpt`、`eco_wrapper_sta.log`；`GPU-FINAL-REPORT.md` §6、`fullchip.rpt` | CPU +0.0290318888/+0.1187212584 ns；GPU -19.302 ns（arrival 37.149/required 17.847） |
| B3.2 测试条件 | 1/1 | `REPORT.md` B3.2；`GPU-FINAL-REPORT.md` §3；`handcalc/conditions.json` | tt/1.8V/25°C/100MHz/翻转率 SAIF 来源全列 |
| B3.3 正确性论证 | 1/1 | `release/SPEC.json`；`release/data/golden/vectors.jsonl`；`a1_a2_evidence.json`；`cpu-1000-gate.json`；`gpu/.../gate-matrix.json` | golden sha `b96fc48d…`；逐位 `output_bits`；四面 1000/1000 + gate 0 mismatch |
| B4.1 一图一论点 | 1/1 | `cpu/submission/report/figures/fig1..fig4*.svg` + `REPORT.md` B4.1；`GPU-FINAL-REPORT.md` §9 6 张 SVG | 10 图逐图单一论点/结论 |
| B4.2 口径不混 | 1/1 | `REPORT.md` B4.2；`GPU-FINAL-REPORT.md` §8；`cpu-1000-gate/raw/*_run.log` | 硬件 cycles、仿真 wall s、host 比较次数、换算 ms 分开 |
| B4.3 来源与未完成 | 1/1 | `REPORT.md` B4.3；`GPU-FINAL-REPORT.md` §8/§5.5；`EVIDENCE-DISCREPANCIES.md` | 引用/自带/新改/待办齐全；过期表述有勘误 |

## C 理解（20 分）

| 检查点 | 得分 | 主要证据文件 | 关键锚点 / 结论 |
|---|---:|---|---|
| C.1 原理 | 5/5 | `REPORT.md` C.1；`GPU-FINAL-REPORT.md` §2.1/§4.5；`handcalc/format-variants.json` | 三算子数值链 + CPU/GPU 差异 + 配置推论；sat8 0/7840 位变化、round_trunc 190/250 条 4922 位变化 |
| C.2 瓶颈 | 5/5 | `REPORT.md` C.2；`GPU-FINAL-REPORT.md` §5.4；`baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt`；`full1000-metrics.json`；`fullchip.rpt` | P3 58.8% 算子周期、-45.71%；helper noinline 瓶颈；P2 预测 1.01812→1.10855×；v3 -19.302 ns 单列 |
| C.3 实验设计 | 5/5 | `REPORT.md` C.3；`ablations-2026-12-17/`；`GPU-FINAL-REPORT.md` §5.3；`posthoc-ablation.json`；`inline-transfer-study.json` | 单一因素、固定输入/时钟/种子、I-cache 替代解释用 I-bus 支持、边界写明 |
| C.4 反思与迁移 | 5/5 | `REPORT.md` C.4；`GPU-FINAL-REPORT.md` §5.5；`a2/STATUS.md`；`handcalc/*`；`inline-transfer-study.json` | I-cache/placement/耦合/验证教训；LE/Elmore/αCV²f/P2 失效量化；可验证迁移预测（含被证伪后修正） |

## D 优化（工作包实测，20 分）

| 检查点 | 得分 | 主要证据文件 | 关键锚点 / 结论 |
|---|---:|---|---|
| D.1 算子变快 CPU | 3/3 | `cpu/.../results/cpu-1000-rtl/cpu-1000-rtl.json`；`cpu-1000-gate.json`；`raw/{baseline,optimized}_console.log` | geomean **1.3420476634×**（P1 1.18770/P2 1.42127/P3 1.42945），RTL 与门级同值 |
| D.1 算子变快 GPU | 3/3 | `gpu/.../p2.../results/full1000-metrics.json`；`gpu/.../p3.../results/gate-matrix.json`；`raw/gate-matrix/` | RTL **1.3136769×**；门级 **1.3076819×**；0 mismatch/0 race |
| D.2 有效晋升 CPU | 2/2 | `physical-cpu/a2/results/final-2026-12-16/{README.md,eco_wrapper_sta.log,eco_wrapper_route.log,eco_wrapper_drc.rpt,final_check_antenna.log}`；`cpu-1000-rtl.json`；`cpu-1000-gate.json` | WNS +0.0290318888/+0.1187212584 ns、TNS 0、DRC 0、antenna 0；双臂 1000/1000、1.34205× |
| D.2 有效晋升 GPU | 2/2 | `gpu/.../p3.../patches/0001...`、`0002...`；`p2.../patches/0003...`；`release/release.json`；`full1000-metrics.json`；`gate-matrix.json`；`raw/gate-matrix/*.ordinals.jsonl.gz` | 软件不改硬件；冻结物理 PASS（+0.09/+0.178/DRC0/antenna0）；RTL+门级 2000/2000 正确、1.31368×/1.30768×；v3 HOLD 披露 |
| D.3 说清原因 CPU | 2/2 | `ablations-2026-12-17/{README.md,interactive_ablations.json,*_chat.log}` | 关 Q5 +26.7%、Q22 +13.1%、inline +3.1%、baseline +24.8% |
| D.3 说清原因 GPU | 2/2 | `gpu/.../p3.../results/ablations.json`；`p2.../results/posthoc-ablation.json`；`inline-transfer-study.json` | pow2/packed 消融；A/B/C 10 ordinal；Q5 253–289 vs 35、exp ~59 vs 20 instr；inline 预测修正 |
| D.4 小模型变快 CPU | 2/2 | `cpu/.../results/nanochat-timing-table.json`；`baseline-cpu-rtl.txt`/`optimized-cpu-rtl.txt`；`interactive/results/chat-sqrt5.txt` | 首 token -20.04%、每 token -17.51%、整次会话 -18.23%（交互 -19.88%） |
| D.4 小模型变快 GPU | 2/2 | `gpu/.../results/native-metrics.json`；`NANO.md`；`gpu/evidence/raw/nano/full12/` | 12 题 geomean 1.30458×；一加一 首 token 1.4254×、每 token 1.2249×、整次会话 1.3211× |
| D.5 代价报全 CPU | 1/1 | `REPORT.md` D.5；`cpu-1000-rtl.json`；`cpu-1000-gate.json`；`cpu_power_summary.json` | 面积 8,191,850 µm²/29%；功耗基线 170.471 mW、A2 回放未测；流量 -34.96/-24.89/-51.75%；1 题慢 +7.38%；P1 +3.77% |
| D.5 代价报全 GPU | 1/1 | `gpu/.../p3.../README.md`；`GPU-FINAL-REPORT.md` §2/§5.2；`full1000-metrics.json` | 面积不变；功耗未测；P3 D-cache -22.02%/DMA -5.17%；P2 子集与 P1 未测写明；无变慢（最差 1.00160×） |
