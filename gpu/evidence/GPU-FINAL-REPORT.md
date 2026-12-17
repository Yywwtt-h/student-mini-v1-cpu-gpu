# GPU 综合报告（优化、正确性、手算对照与证据索引）

生成日期：2026-12-18。范围：GPU 侧工作包与 GPU-only 证据；未触碰 CPU 侧文件。
本报告把评分所需的报告证据集中在一处；数字由 `gpu/analysis/scripts/build_report.py` 从 JSON/CSV 重新生成，避免正文与数据不一致。

## 1. 范围、基线与版本绑定（A1.4 / A4.2 / A4.3）

- 平台：GPU。冻结记录：`gpu/assets/data/records/gpu.jsonl`，1000 条，SHA-256 `bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee`；golden vectors SHA-256 `b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974`。
- 优化补丁：`gpu/optimizations/p3-gpu-fast-numeric/patches/0001-p3-gpu-fast-numeric.patch`（SHA-256 `b6d538d5f5151d72396896b97925866c0d5538422d67ebd3f6f70cd48a80b096`），只修改 `software/student_mini_scalar.c` 的设备端 P3 数值路径；GPU 硬件 RTL/netlist、时钟、输入和 golden 未变。Nano 补丁 `0002-gpu-native-nano-p3-fast-numeric.patch` 同样只修改设备端。
- 优化后最终标量源 SHA-256：`9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9`；重建 release 边界 `project-banked.v` SHA-256：`bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`。
- 工具链/模型/测试集版本：
  - 工具版本（`conditions.json` `tool_versions`）：ORFS `aabf2a39`，OpenROAD `90e29809c3`，OpenSTA `3.1.0`，Yosys `0.69`，Verilator `5.050`，Vortex `b8c5a24`，OpenRAM `1.2.50`。
  - 标准单元 Liberty：`sky130_fd_sc_hd__tt_025C_1v80.lib`，SHA-256 `ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9`；工艺角 `sky130hd tt`，电压 1.8 V，温度 25 °C。
  - Nano 模型：NanoChat 11,344 个 int8 参数，1 layer、hidden 16、1 head、vocab 256、context 32、max generated 12；字符词表 106 字符 + 6 special = 112 个已用 id；模型卡 `gpu/assets/data/nano/model-card.json`（状态 `PASS`，mismatches/holds = 0/0）。

### 1.1 结果文件中的 seed / 输入校验值（A4.2）

| 结果文件 | seed 记录 | 输入校验值 | 说明 |
|---|---|---|---|
| `gpu/optimizations/p3-gpu-fast-numeric/results/metrics.json` / `metrics.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | 1000 条 RTL 重放主结果；`provenance.json` 记录 records/vectors/boundary/source/patch SHA |
| `results/ablations.json` | 每个 sample 已补 `seed` | 每个 sample 已补 `input_sha256` | 另记录 `boundary_project_banked_sha256`、`records_sha256`、`vectors_sha256`、`prng` |
| `results/native-metrics.json` | 顶层及每个 `questions[i]`/baseline/optimized/first-token 记录 `seed=0`，并注明确定性 argmax 无 RNG | 每个记录补 `input_image_sha256`（image.bin SHA）、`prompt_tokens`、`question` | 来源：4 个 selected image manifest |
| `results/native-provenance.json` | 补 `seed_semantics` | 绑定 build/binary/run/record SHA | 与 `native-metrics.json` 互相对应 |
| `results/gate-replay.json` | 每条记录已补 `seed` | 每条记录已补 `input_sha256`、`trace_sha256` | 另记录 records/vectors SHA |
| `gpu/assets/power/completion.json` | 每记录 `seed` | 每记录 `input_sha256`（30 条 p1/p2/p3 记录） | 每个 seed 的 SAIF/activity SHA 也在 `records` 中 |

### 1.2 原始日志/数据副本（A4.3）

- `gpu/evidence/raw/` 保存了本报告引用的原始日志压缩副本，共 22 个文件：`gpu/evidence/raw/fullchip-sta-v3/sta-real.log.gz`、`gpu/evidence/raw/top-v3/`（route/finish/audit JSON 与日志）、`gpu/evidence/raw/nano/`（4 题 baseline/optimized + first-token 的 transcript）、`gpu/evidence/raw/gate-replay/`（代表性回放日志）。所有文件哈希列在 `gpu/evidence/raw/SHA256SUMS`。
- v3 全芯片 STA 工作包已有 `gpu/evidence/fullchip-sta-v3/fullchip.rpt`、`completion.json`、`6_report.json`、`5_2_route.json`、`audit.log`；其 STA 详细 fields 报告与手算输入输出在 `gpu/evidence/handcalc/sta-fields/`。
- `gpu/evidence/handcalc/conditions.json` 给出条件字段和来源；`power-abcvf.json/csv`、`logical-effort-vs-sta.json/csv`、`elmore-vs-spef.json/csv` 给出可机读的手算与 STA/SPEF 对照。

## 2. 正确性与优化结果（A1/A2/D）

- 1000 条 GPU RTL 重放（P3 330 + P1 330 + P2 340）全部完成：`records_measured=1000`，`mismatches=[]`，`class_drift=[]`；P3 valid 250 条、P3 330 条几何平均 **1.97605×**，全 1000 条 **1.25750×**（`metrics.json` `summary`；`README.md` 表格一致）。P1 1.00680×、P2 1.00628×；最差题 1.00160×，无变慢题。
- Host 等价性：`results/host-equiv.txt` 16,501,000 次比较，0 失败；A1 数据类型/范围/舍入与饱和的逐位等价论证见 `design.md` 第 61–77 行。
- 布线后门级重放：目前只有 3 条代表记录（P3 ordinal 660、P1 0、P2 330），均 0 mismatched cycles / 0 races（`results/gate-replay.json`）。这**不是**全 1000 条门级通过，报告和 `GATE-REPLAY.md` 均如实注明；全量 1000 条优化前后门级重放仍是未完成项。
- Nano（D.4）：4 题 GPU RTL session geomean **1.3022×**；`一加一？` session 8,394,731→6,354,437 cycles（1.3211×），首 token 4,344,767→3,048,018（1.4254×），后续 per-token 1,012,491→826,604.8（1.2249×）；host 等价 1,212/1,212 通过。其余 8 题只有 host 等价，未跑 GPU RTL；Nano 门级未跑（`NANO.md`）。
- 物理状态（与 P3 软件优化分开）：冻结 release 物理 PASS；GPU-only 10000 µm 重签核 v3 顶层 DRC 0、天线 0、PDM PASS，但块残余 DRC 0/0/1/0、天线 9，全芯片 setup WNS −19.302 ns / hold −1.511 ns，因此 100 MHz 重签核仍为 **HOLD**（`gpu-physical-signoff.json`、`top-route-v3.json`）。

## 3. 测试条件表（B3.2）

| 项目 | 数值/来源 |
|---|---|
| 工艺角 | sky130hd tt；`sky130_fd_sc_hd__tt_025C_1v80.lib`（SHA-256 `ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9`） |
| 电压/温度 | 1.8 V / 25 °C（`conditions.json`；`gpu/assets/power/completion.json` `corner`） |
| 时钟 | core_clock 10.0 ns（100 MHz）；io_clock 虚拟时钟 10.0 ns、latency 4.5 ns、I/O delay 0.5 ns；`fullchip-sta-v3/fullchip.rpt`、`gpu/assets/physical/top/6_final.sdc`、`gpu/config/gpu_constraint.sdc` |
| 翻转率来源 | `gpu/assets/power/p1-seed01/window.saif.gz`（门级 SAIF 回放，非 vectorless）；窗口 1,080,030,000 ps = 0.00108003 s，checked_cycles 108,003，total_toggles 6,838,599,456；每个 net 的 TC 用于 `power-abcvf.json`；seed01 top annotation 99.78%，30 条记录最小 97.53% |
| 功耗报告条件 | 100 MHz，tt/1.8 V/25 °C；`gpu/assets/power/p1-seed01/power.rpt.gz` top internal 0.2296 mW、switching 0.5984 mW；`completion.json` 全芯片 p1-seed01 dynamic 1263.180 mW |
| RTL 重放条件 | 10 ns 时钟；同一重建 release 边界（`bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`）；P3 counter classes 0/4/7；每记录 seed/input 见 `metrics.json` |
| Nano 条件 | 冻结 backend `simx` 的 12 题 session；GPU RTL 4 题于 boundary `ae31e53cebd3…`、100 MHz；host 等价 1,212 sessions（`conditions.json` `nano`） |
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

## 5. 设计取舍、预测与未完成（B2 / B4.3）

- 已完成的对照（B2.3 部分）：同一边界 `ae31…` 的 ordinal 670 cycles：baseline 360,474；关 Q5 pow2 163,456；关 Q22 pow2 148,887；关两者 163,350；final v3 **148,753**；fast numeric + packed loads 165,679（更慢，已舍弃）。硬件面积不变（software-only），优化后功耗/能耗 `没有测`；这些数字在 `gpu/optimizations/p3-gpu-fast-numeric/results/ablations.json` 与 `design.md`。
- **尚未完成**：按规则新增的“动手前写下算式和预计数→改动→实测对照”的预注册实验尚未执行，因此本报告不声称 B2.1/B2.2 证据；后续需在新提交中先写预测再改代码。Nano 开放问题（如“根号5等于几？”）GPU RTL 记录、12 题完整 GPU RTL token 记录、Nano 布线后网表 token 记录也尚未完成，不声称 A3.2/A3.5 通过。
- 关键区分：P3 是设备端标量软件优化，不是硬件改动；D.2 的父版本应取冻结 release 硬件（`gpu/assets/data/summary/physical.json` 的冻结物理 PASS），不要把独立未闭合的 10000 µm v3 物理重签核混作 P3 的硬件签核。

## 6. 时序方程与正确性论证（B3.1 / B3.3）

- B3.1 时序方程（`fullchip-sta-v3/fullchip.rpt` 第 1 条路径；`handcalc/sta-fields/sta-fields.rpt`）：data arrival = **37.149 ns**，data required = **17.847 ns**，setup slack = required − arrival = 17.847 − 37.149 = **-19.302 ns**（VIOLATED）。required 由 capture clock 18.148 ns − setup 0.301 ns = 17.847 ns；arrival 由 launch macro clk1（14.369 ns）+ macro clk→dout 2.724 ns + 43 级 data path 20.058 ns 组成，逐级 4 位小数累加为 37.150 ns（报告 3 位显示 37.149 ns，差 0.001 ns 为舍入）。
- B3.3 正确性论证：golden 标准答案来自 `gpu/assets/data/records/gpu.jsonl` 绑定的 golden `vectors.jsonl`（SHA-256 `b96fc48d…8b974`），逐位 `output_bits` 与 golden 比较；RTL 1000/1000 `mismatches=[]`；host 等价 16,501,000 次 0 失败；门级代表 3 条 0 mismatch/0 race。舍入/饱和等价关系（Q5.11/Q22 幂等 shift+RNE、饱和阈值 `128*significand`、32-bit divu 精确条件、SiLU/BF16 原 helper 不变）见 `design.md` 的 Correctness argument 一节。

## 7. Nano 回答原因解释（A3.4）

- 训练数据/模型形态（`gpu/assets/data/nano/model-card.json`、`gpu/sources/scripts/train_student_mini_nano.py` `DOMAINS`/`dataset()`）：这是 1 layer、hidden 16、1 head、vocab 256、context 32、11,344 个 int8 参数的字符级小模型；训练集只有 718 条经过前后缀增广的样本，验证 8 条、测试 12 条，只有 4 个领域（greeting/identity/weather/arithmetic），每个领域 12 个固定问法共用**同一个固定答案字符串**（例如 greeting→“你好！”，identity→“我是小助手。”，weather→“我无法获知实时天气。”，arithmetic→“等于二。”）。
- 因此冻结测试中的 12 题输出来自词表/训练模板记忆与 11,344 参数的受限拟合：它学到的是短问法到领域答案的映射和字符序列，不具备通用世界知识或任意算术能力。天气题“今天天气怎么样？”在测试集，但训练集中有 12 个同类天气问法全部标为“我无法获知实时天气。”，模型输出该诚实回退；这解释的是“为什么这样回答”，不是运行时查询天气。对于训练领域之外的开放问题（如根号5），需要另行运行记录；现有材料尚未完成 A3.2 的开放问题 GPU RTL 记录。
- 12 道冻结题输出与 expected tokens 逐 token 一致（`sessions.json`）；GPU RTL 实测的 4 题 token 与 golden 一致，host 等价 1,212/1,212 全字节一致（`NANO.md`、`native-metrics.json`）。

## 8. 口径与来源（B4.2 / B4.3）

- 平台/单位：RTL 结果用 cycles（`metrics.json`、`NANO.md`）；host 等价测试用测试次数（16,501,000 / 1,212），不混作 GPU 周期；Nano 100 MHz 换算为 63.54 ms 是由 6,354,437 RTL cycles 推导，并明确不是 host 耗时（`NANO.md`）。物理长度用 µm、时延用 ns、功耗用 mW/W，均在表中写明。
- 引用与改动：冻结 `gpu/assets/...`、`gpu/sources/...` 属于原工作包；新增改动为 `gpu/optimizations/p3-gpu-fast-numeric/patches/0001...`、`0002...`、`gpu/analysis/scripts/` 的手算/报告脚本、`gpu/evidence/raw/` 副本和本报告；未改 CPU 文件。未完成项已在第 2、5、7 节列出。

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

## 10. 代码与结果文件

- `gpu/analysis/scripts/build_report.py`：生成本报告；`liberty_effort.py`：Liberty NLDM 特征化逻辑努力；`handcalc.py`：逻辑努力/Elmore；`spef_elmore.py`：SPEF RC 树 Elmore；`power_abcvf.py`：αCV²f 手算；`generate_figures.py`：生成 5 张 SVG；`add_run_provenance.py`：补 seed/input 元数据；`copy_raw_evidence.sh`：收集原始日志副本。
- `gpu/evidence/handcalc/sta-fields/sta-fields.rpt`：v3 同一 STA 的详细逐级 fields 报告（由 `gpu/analysis/run_sta_fields.sh` 生成）；`gpu/evidence/handcalc/README.md` 记录复现命令和输入哈希。
- 证据文件：`gpu/evidence/raw/SHA256SUMS`、`gpu/evidence/handcalc/logical-effort-vs-sta.{json,csv}`、`elmore-vs-spef.{json,csv}`、`power-abcvf.{json,csv}`、`conditions.json`、`gpu/evidence/GPU-RESIGNOFF-REPORT.md`、`gpu/evidence/top-route-v3.{md,json}`。
- 一键脚本（在已准备好的 GPU WSL 环境中运行，不负责从零安装工具）：`SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh`；步骤和前置条件见 `gpu/analysis/README.md`。

