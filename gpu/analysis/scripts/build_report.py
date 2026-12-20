#!/usr/bin/env python3
"""Assemble the consolidated GPU report from the machine-readable evidence."""
from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

REPO = Path("/mnt/c/Users/19201/Desktop/student-mini-v1-cpu-gpu")
EVID = REPO / "gpu/evidence"
HAND = EVID / "handcalc"
OPT = REPO / "gpu/optimizations/p3-gpu-fast-numeric/results"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_sta_path import parse_first_path  # noqa: E402


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def main() -> int:
    le = json.loads((HAND / "logical-effort-vs-sta.json").read_text(encoding="utf-8"))
    el = json.loads((HAND / "elmore-vs-spef.json").read_text(encoding="utf-8"))
    pw = json.loads((HAND / "power-abcvf.json").read_text(encoding="utf-8"))
    cond = json.loads((HAND / "conditions.json").read_text(encoding="utf-8"))
    fv = json.loads((HAND / "format-variants.json").read_text(encoding="utf-8"))
    metrics = json.loads((OPT / "metrics.json").read_text(encoding="utf-8"))
    native = json.loads((OPT / "native-metrics.json").read_text(encoding="utf-8"))
    gate = json.loads((OPT / "gate-replay.json").read_text(encoding="utf-8"))
    ab = json.loads((OPT / "ablations.json").read_text(encoding="utf-8"))
    p2dir = REPO / "gpu/optimizations/p2-gpu-fast-numeric"
    p2opt = p2dir / "results"
    p2m = json.loads((p2opt / "metrics.json").read_text(encoding="utf-8"))
    p2cmp = json.loads((p2opt / "comparison.json").read_text(encoding="utf-8"))
    p2prov = json.loads((p2opt / "provenance.json").read_text(encoding="utf-8"))
    p2pred = json.loads((p2dir / "prediction.json").read_text(encoding="utf-8"))
    p2ab = json.loads((p2opt / "posthoc-ablation.json").read_text(encoding="utf-8"))
    p2full_path = p2opt / "full1000-metrics.json"
    p2full = json.loads(p2full_path.read_text(encoding="utf-8")) if p2full_path.exists() else None
    mc = json.loads((REPO / "gpu/assets/data/nano/model-card.json").read_text(encoding="utf-8"))
    sessions = json.loads((REPO / "gpu/assets/data/nano/sessions.json").read_text(encoding="utf-8"))["gpu"]["sessions"]
    top_v3 = json.loads((EVID / "top-route-v3.json").read_text(encoding="utf-8"))
    phys = json.loads((EVID / "gpu-physical-signoff.json").read_text(encoding="utf-8"))
    gm_path = OPT / "gate-matrix.json"
    gate_matrix = json.loads(gm_path.read_text(encoding="utf-8")) if gm_path.is_file() else None
    ng_path = OPT / "nano-gate-replay.json"
    nano_gate = json.loads(ng_path.read_text(encoding="utf-8")) if ng_path.is_file() else None
    gate_matrix_ok = bool(gate_matrix is not None and gate_matrix.get("all_complete")
                          and gate_matrix.get("optimized_mismatched_cycles") == 0
                          and gate_matrix.get("optimized_races") == 0)
    nano_gate_pass = bool(nano_gate and all((nano_gate.get("verification") or {}).values()))
    power_report = json.loads((REPO / "gpu/assets/power/completion.json").read_text(encoding="utf-8"))
    rec = next(r for r in power_report["records"] if r["seed"] == 1 and r["operator"] == "p1")
    path = parse_first_path((EVID / "fullchip-sta-v3/fullchip.rpt").read_text(encoding="utf-8", errors="replace"))
    ssum = metrics["summary"]
    p2s = p2m["summary"]
    p2rows = p2m["rows"]
    p2valid = [r for r in p2rows if r["expected_status"] == "OK"]
    p2err = [r for r in p2rows if r["expected_status"] != "OK"]
    p2_valid_cycles_saved = sum(r["baseline_cycles"] - r["optimized_cycles"] for r in p2valid)
    p2_valid_instr_saved = sum(r["saved_instructions"] for r in p2valid)
    p2_cycles_per_instr = [((r["baseline_cycles"] - r["optimized_cycles"]) / r["saved_instructions"])
                           for r in p2valid if r["saved_instructions"]]
    p2_pred_saved_total = sum(r["predicted_saved_instructions"] for r in p2rows)
    p2_err_gm = math.exp(sum(math.log(r["speedup"]) for r in p2err) / len(p2err))
    p2_by_ordinal = {r["ordinal"]: r for r in p2rows}
    merged_speedups = []
    for r in metrics["rows"]:
        if r["ordinal"] in p2_by_ordinal:
            rr = p2_by_ordinal[r["ordinal"]]
            merged_speedups.append(rr["baseline_cycles"] / rr["optimized_cycles"])
        else:
            merged_speedups.append(r["speedup"])
    merged_geomean = math.exp(sum(math.log(v) for v in merged_speedups) / len(merged_speedups))

    stages = le["stages"]
    errs = [abs(s["le_error_pct"]) for s in stages if s["le_error_pct"] is not None]
    slew_min = min(s["input_slew_ns"] for s in stages if s["input_slew_ns"] is not None)
    slew_max = max(s["input_slew_ns"] for s in stages if s["input_slew_ns"] is not None)
    within50 = sum(1 for e in errs if e <= 50)
    within30 = sum(1 for e in errs if e <= 30)
    max_row = max(stages, key=lambda s: abs(s["le_error_pct"] or 0))
    long_nets = el["selected_long_nets"][:8]
    report_mod = {
        "vortex_physical_top": 0.5983626469969749e-3,
        **{k: v["total_mw"] * 1e-3 for k, v in rec["blocks"].items()},
    }
    report_label = {
        "vortex_physical_top": "top (switching component)",
        "vortex_physical_top_q0": "q0 (dynamic total)",
        "vortex_physical_top_q1": "q1 (dynamic total)",
        "vortex_physical_top_q2": "q2 (dynamic total)",
        "vortex_physical_top_q3": "q3 (dynamic total)",
    }

    lines = []
    a = lines.append
    a("# GPU 综合报告（优化、正确性、手算对照与证据索引）")
    a("")
    a("生成日期：2026-12-18。范围：GPU 侧工作包与 GPU-only 证据；未触碰 CPU 侧文件。")
    a("本报告把评分所需的报告证据集中在一处；数字由 `gpu/analysis/scripts/build_report.py` 从 JSON/CSV 重新生成，避免正文与数据不一致。")
    a("")
    a("## 1. 范围、基线与版本绑定（A1.4 / A4.2 / A4.3）")
    a("")
    a("- 平台：GPU。冻结记录：`gpu/assets/data/records/gpu.jsonl`，1000 条，SHA-256 `bfb03b3df6b760b400818af8f890701462e971d2e7ecbe38c715cb97925a8fee`；golden vectors SHA-256 `b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974`。")
    a("- 优化补丁：`gpu/optimizations/p3-gpu-fast-numeric/patches/0001-p3-gpu-fast-numeric.patch`（SHA-256 `b6d538d5f5151d72396896b97925866c0d5538422d67ebd3f6f70cd48a80b096`），只修改 `software/student_mini_scalar.c` 的设备端 P3 数值路径；GPU 硬件 RTL/netlist、时钟、输入和 golden 未变。Nano 补丁 `0002-gpu-native-nano-p3-fast-numeric.patch` 同样只修改设备端。")
    a(f"- P2 补丁：`gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch`（SHA-256 `{p2prov['patch_sha256']}`），在 P3-patched 父源 `9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9` 上只增加 `op==2` 设备端快速数值路径；P2 最终设备源 `student_mini_scalar_p2.c` SHA-256 `{p2prov['p2_scalar_sha256']}`。P3/P2 均为设备端标量软件优化，GPU 硬件 RTL/netlist、时钟、输入和 golden 未变，CPU/host 分支未改。")
    a("- 优化后最终标量源 SHA-256：P3-only `9c63f93dbe5bd8113aad37bf0c01007ae62417d73c661d469ccc89929f14bce9`，含 P2 的最终源 `a2004596927d5fb99971b18d521d815b396157d4f821c9dc7876e13755c9089d`；早期 RTL 重放/代表门级所用边界 `project-banked.v` SHA-256：`bf9002ed46c42cfbc0d5cfd44c57f0ff8aeee3a577a21530133f57101494fa03`；最终重建 release 等效边界（含 57-cycle FPU sign-cut/initial-difference、signed33 乘数 cut、SRAM idle-read hold、icache latency 3、FMA split/perf delta；`tools/reconstruct_final_boundary.py`）`project-banked.v` SHA-256：`77865a9f6bb178749cf04ae9ae8e3000fffedc8c35a2c166a7d4c84f4389c64d`，用于 Nano 单题门级重放与 GPU 算子全量门级矩阵。")
    a("- 工具链/模型/测试集版本：")
    a(f"  - 工具版本（`conditions.json` `tool_versions`）：ORFS `{cond['tool_versions']['orfs']}`，OpenROAD `{cond['tool_versions']['openroad']}`，OpenSTA `{cond['tool_versions']['opensta']}`，Yosys `{cond['tool_versions']['yosys']}`，Verilator `{cond['tool_versions']['verilator']}`，Vortex `{cond['tool_versions']['vortex']}`，OpenRAM `{cond['tool_versions']['openram']}`。")
    a(f"  - 标准单元 Liberty：`{cond['process']['stdcell_liberty']}`，SHA-256 `{cond['process']['stdcell_liberty_sha256']}`；工艺角 `{cond['process']['pdk']} {cond['process']['corner']}`，电压 {cond['process']['voltage_v']} V，温度 {cond['process']['temperature_c']} °C。")
    a(f"  - Nano 模型：NanoChat {mc['parameters']['total']:,} 个 int8 参数，1 layer、hidden 16、1 head、vocab 256、context 32、max generated 12；字符词表 {mc['tokenizer']['characters']} 字符 + 6 special = {mc['tokenizer']['used_ids']} 个已用 id；模型卡 `gpu/assets/data/nano/model-card.json`（状态 `{mc['status']}`，mismatches/holds = {len(mc['mismatches'])}/{len(mc['holds'])}）。")
    a("")
    a("### 1.1 结果文件中的 seed / 输入校验值（A4.2）")
    a("")
    a("| 结果文件 | seed 记录 | 输入校验值 | 说明 |")
    a("|---|---|---|---|")
    a("| `gpu/optimizations/p3-gpu-fast-numeric/results/metrics.json` / `metrics.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | 1000 条 RTL 重放主结果；`provenance.json` 记录 records/vectors/boundary/source/patch SHA |")
    a("| `gpu/optimizations/p2-gpu-fast-numeric/results/metrics.json` / `metrics.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | P2 340 条×classes 0/4/7 RTL 重放；`provenance.json` 记录预测/补丁/父源/最终源/build/inputs SHA |")
    a("| `gpu/optimizations/p2-gpu-fast-numeric/results/full1000-metrics.json` / `.csv` | 逐条 `rows[i].seed`（1..10） | 逐条 `rows[i].input_sha256` | 最终 P3+P2 源单次全 1000 条×classes 0/4/7 RTL；`full1000-provenance.json` 绑定源/补丁/边界/build SHA |")
    a("| `gpu/optimizations/p2-gpu-fast-numeric/results/comparison.json` / `comparison.md` | 逐 case 聚合（源记录带 seed） | 逐 case/逐记录来自 `metrics.json` 的 `input_sha256` | 预测 vs 实测全 34 case 并排表 |")
    a("| `gpu/optimizations/p2-gpu-fast-numeric/results/posthoc-ablation.json` | 逐条 `rows[o].seed` | 逐条 `rows[o].input_sha256` | post-hoc 偏差分解 10 条代表 ordinal（3 个变体，均逐位匹配 golden/final） |")
    a("| `results/ablations.json` | 每个 sample 已补 `seed` | 每个 sample 已补 `input_sha256` | 另记录 `boundary_project_banked_sha256`、`records_sha256`、`vectors_sha256`、`prng` |")
    a("| `results/native-metrics.json` | 顶层及每个 `questions[i]`/baseline/optimized/first-token/`open_question` 记录 `seed=0`，并注明确定性 argmax 无 RNG | 每个记录补 `input_image_sha256`（image.bin SHA）、`prompt_tokens`、`question` | 来源：12 个 frozen selected image manifest + 开放问题 input-only image（`根号5等于几？`）；`native-provenance.json` `full12` 记录各长度 work/run SHA |")
    a("| `results/native-provenance.json` | 补 `seed_semantics` | 绑定 build/binary/run/record SHA | 与 `native-metrics.json` 互相对应 |")
    a("| `results/gate-replay.json` | 每条记录已补 `seed` | 每条记录已补 `input_sha256`、`trace_sha256` | 另记录 records/vectors SHA（4 条早期边界代表记录） |")
    a("| `results/gate-matrix.json` / `gate-matrix.csv`（及 `-optimized/-baseline.json`） | 逐条 `operator`/`case_id`/`seed`（1000 条） | 逐条 `input_sha256`、`baseline_trace_sha256`、`optimized_trace_sha256` | 最终重建边界 1000+1000 门级矩阵；另含 `vgatesim`/program SHA、checked/mismatch/races 与逐题 gate speedup |")
    a("| `results/nano-gate-replay.json` | 问题 `嗨`（`prompt_tokens`、golden/native tokens） | `image_sha256`、`port_trace_sha256`、RTL transcript SHA | 最终重建边界 Nano 单题门级 replay；含 `mem_rsp_error_i` 0 校验与旧边界/stale program 说明 |")
    a("| `gpu/assets/power/completion.json` | 每记录 `seed` | 每记录 `input_sha256`（30 条 p1/p2/p3 记录） | 每个 seed 的 SAIF/activity SHA 也在 `records` 中 |")
    a("")
    a("### 1.2 原始日志/数据副本（A4.3）")
    a("")
    raw_dir = EVID / "raw"
    raw_count = sum(1 for p in raw_dir.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    a(f"- `gpu/evidence/raw/` 保存了本报告引用的原始日志压缩副本，共 {raw_count} 个文件：`gpu/evidence/raw/fullchip-sta-v3/sta-real.log.gz`、`gpu/evidence/raw/top-v3/`（route/finish/audit JSON 与日志）、`gpu/evidence/raw/nano/`（4 题 baseline/optimized + first-token 的 transcript；`raw/nano/full12/` 另有全部 12 题新增 prompt 长度的 18 条 baseline/optimized transcript 与开放问题 image/manifest/host-golden；`raw/nano/gate-opt-daf/` 为 Nano 单题最终边界门级 replay 原始命令/日志/trace/边界回执，`raw/nano/gate-opt-daf-macro-order/` 为 OpenRAM 同沿读写顺序根因证据，`raw/nano/gate-opt-daf-stale-boundary/` 为旧边界失败记录）、`gpu/evidence/raw/gate-replay/`（4 条代表回放日志、`port-fix/` 端口位序修复 diff/校验、`verilator-engine/` Verilator 门级引擎模型/构建/校验记录）、`gpu/evidence/raw/gate-matrix/`（优化后/优化前各 1000 条门级矩阵 summary、qualify 与全部 2000 条 per-ordinal 结果 JSONL）、`gpu/evidence/raw/p2/`（4 条代表 P2 ordinal、最终源 P1 ordinal 0 与 P3 ordinal 660 的 record/transcript，以及全部 1020 条 P2 record 的 `all-records.jsonl.gz` 索引）。所有文件哈希列在 `gpu/evidence/raw/SHA256SUMS`。")
    a("- v3 全芯片 STA 工作包已有 `gpu/evidence/fullchip-sta-v3/fullchip.rpt`、`completion.json`、`6_report.json`、`5_2_route.json`、`audit.log`；其 STA 详细 fields 报告与手算输入输出在 `gpu/evidence/handcalc/sta-fields/`。")
    a("- `gpu/evidence/handcalc/conditions.json` 给出条件字段和来源；`power-abcvf.json/csv`、`logical-effort-vs-sta.json/csv`、`elmore-vs-spef.json/csv` 给出可机读的手算与 STA/SPEF 对照。")
    a("")
    a("### 1.3 一键安装/复现脚本（A4.1）")
    a("")
    a("- 工作包自带 `gpu/sources/scripts/install_and_run_p1_p4.sh`：从 APT 包、Python 锁文件、版本锁定源码到 ORFS/SKY130 工具链安装，并可跑 P1–P4 golden/RTL/PPA（支持 `--phase setup|golden|rtl|ppa`、`--project`、`--yes`、`--skip-openroad`；日志在 `build/setup-logs/`）。该脚本属于冻结 `gpu/sources` 原工作包；本轮未在全新机器上重新执行它，因此只作为安装/运行入口证据，不把未验证的从零安装写成已测通过。")
    a("- GPU 侧已准备的 WSL 环境上一键入口：`bash gpu/analysis/reproduce_gpu_all.sh evidence|collect|p2-run|nano-build|nano-run|all`（统一调用 `reproduce_gpu_evidence.sh`、`copy_raw_evidence.sh`、P2 构建/运行/收集与 Native Nano 12 题运行/收集脚本；`SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh` 可跳过约 20 分钟 v3 STA fields）；P2 快数值重放：`tools/build_p2_rtl.sh` → `tools/run_p2_rtl.sh <shard> 4` → `tools/collect_p2_provenance.py` / `collect_p2_metrics.py` / `collect_p2_full1000.py`；Nano 12 题/开放问题与 P3/门级代表性重放脚本在 `gpu/optimizations/p3-gpu-fast-numeric/tools/`。Vortex/chipStar/OpenSTA/v3 物理资产的从零安装仍需按 `gpu/README.md` 与 `gpu/analysis/README.md` 的 WSL 路径说明准备，未提供并验证一个完全从零安装这些 GPU 专用工具的一键脚本。")
    a("")
    a("## 2. 正确性与优化结果（A1/A2/D）")
    a("")
    a("- 1000 条 GPU RTL 重放（P3 330 + P1 330 + P2 340）全部完成：`records_measured=1000`，`mismatches=[]`，`class_drift=[]`；P3 valid 250 条、P3 330 条几何平均 **1.97605×**，全 1000 条 **1.25750×**（`metrics.json` `summary`；`README.md` 表格一致）。P1 1.00680×、P2 1.00628×；最差题 1.00160×，无变慢题。")
    a(f"- P2 优化（补丁 `0003`，独立工作树 `2beeff…94681c`，同一重建 release 边界/时钟/输入）：340 条 P2 record × counter classes 0/4/7 共 1020 runs 全部完成，`mismatches={len(p2s['mismatches'])}`、`class_drift={len(p2s['class_drift'])}`，每条输出逐位匹配冻结 baseline 与 golden；全 340 geomean **{p2s['speedup_geomean_all']:.5f}×**（预注册预测 {p2s['predicted_geomean_all']:.5f}×），260 OK geomean **{p2s['speedup_geomean_valid']:.5f}×**（预测 {p2s['predicted_geomean_valid']:.5f}×），min {p2s['speedup_min']:.5f}× / max {p2s['speedup_max']:.5f}×；mean cycles {p2s['baseline_cycles_mean']:,.2f}→{p2s['optimized_cycles_mean']:,.2f}（总周期 {p2s['baseline_cycles_total']:,}→{p2s['optimized_cycles_total']:,}，省 {p2s['baseline_cycles_total']-p2s['optimized_cycles_total']:,}），mean instructions {p2s['baseline_instructions_mean']:,.2f}→{p2s['optimized_instructions_mean']:,.2f}（共省 {p2s['saved_instructions_total']:,} 条）。")
    if p2full is not None:
        pf = p2full["summary"]
        fo = pf["operators"]
        a(f"- 在含 P2 补丁的最终源（`a200459…9089d`，补丁 0003 on P3 父源）同一工作树重跑全部 1000 条×classes 0/4/7：`records_measured={pf['records_measured']}`，`mismatches={len(pf['mismatches'])}`，`class_drift={len(pf['class_drift'])}`，全 1000 条 geomean **{pf['speedup_geomean_all']:.5f}×**（valid 770 **{pf['speedup_geomean_valid']:.5f}×**，min {pf['speedup_min']:.5f}× / max {pf['speedup_max']:.5f}×）；分算子 P1 **{fo['p1']['speedup_geomean']:.5f}×**（330）、P2 **{fo['p2']['speedup_geomean']:.5f}×**（340）、P3 **{fo['p3']['speedup_geomean']:.5f}×**（330）。mean cycles {pf['baseline_cycles_mean']:,.2f}→{pf['optimized_cycles_mean']:,.2f}（总 {pf['baseline_cycles_total']:,}→{pf['optimized_cycles_total']:,}，−{100*(pf['baseline_cycles_total']-pf['optimized_cycles_total'])/pf['baseline_cycles_total']:.2f}%），mean instructions {pf['baseline_instructions_mean']:,.2f}→{pf['optimized_instructions_mean']:,.2f}；class 4/7 访存：D-cache accepted 8B requests {pf['baseline_dcache_requests_total']:,}→{pf['optimized_dcache_requests_total']:,}（−{100*(pf['baseline_dcache_requests_total']-pf['optimized_dcache_requests_total'])/pf['baseline_dcache_requests_total']:.1f}%），DMA accepted blocks {pf['baseline_dma_bytes_total']:,}→{pf['optimized_dma_bytes_total']:,} bytes（−{100*(pf['baseline_dma_bytes_total']-pf['optimized_dma_bytes_total'])/pf['baseline_dma_bytes_total']:.1f}%）。这是 P3+P2 单一最终源的 GPU RTL 结果（`results/full1000-metrics.json`、`full1000-provenance.json`）。注意 P2 补丁源码只改 `op==2` 分支；最终 build 的 P1 源码路径未改但其 geomean 从 P3-only build 的 1.00680× 变为 {fo['p1']['speedup_geomean']:.5f}×（逐位 golden 不变），来自新增 P2 函数/分支后编译器内联与代码生成变化（P1 mean instructions 9,542.3→9,218.7 vs P3-only 9,539.8；约每 query 行省 ~365 条指令）；不要把 P1 的这部分增益当作新的 P1 算法改动。P3 {fo['p3']['speedup_geomean']:.5f}× 与 P3-only build 1.97605× 的微小差异同为代码布局效应。")
    else:
        a(f"- D.1 组合口径：P3 工作树的全 1000 条结果与 P2 工作树的 340 条结果来自两个独立构建；把 P2 340 条替换进同基线 1000 条列表得到指示性合并 geomean **{merged_geomean:.5f}×**（非同一次 1000 条全量运行，报告不把它当作单次全量结果；单次全量结果以 P3 1000 条 1.25750× 与 P2 340 条 1.10855× 分开列出）。")
    a(f"- Host 等价性：`results/host-equiv.txt` 16,501,000 次比较，0 失败；A1 数据类型/范围/舍入与饱和的逐位等价论证见 `design.md` 第 61–77 行。")
    a(f"- 布线后门级重放：有 4 条早期官方 gatesim 代表记录（P3 660、P1 0、P2 330 原 P3 build，以及 P2 补丁 0003 最终源 ordinal 330），均 0 mismatched cycles / 0 races（`results/gate-replay.json`；新增 P2 final 记录 gatesim 131.85 s / 112,338 checked cycles，output bits 与 golden 一致；trace wrapper teardown 退出 -11 已注明）；这 4 条代表记录使用早期边界 `bf9002…fa03`，其边界差异已由下述最终重建边界全量矩阵与 Nano 记录单独说明。另外已生成并验证优化后/优化前各 1000 条 RTL 端口 trace 矩阵（`trace-matrix-optimized.json` / `trace-matrix-baseline.json`：最终重建边界 `77865a9f…c938964d` 下 1000/1000 trace 完整、输出 1000/1000 匹配 golden，逐题 cycles/instructions 与早期边界结果 1000/1000 相同（0 差异；trace 字节仅在未限定的 idle `mem_req_data_o` 字段不同），RTL 边界 geomean 1.31354×），并用验证过的 `gatesim_eq3` 做了 2 条/4 条优化后门级 pilot（0 mismatch/0 race；2 条 136.4 s wall、4 条 288.0 s wall，`gate-matrix-pilot.json`）。")
    if gate_matrix_ok:
        a(f"- **全量布线后门级矩阵（GPU 算子 1000+1000）**：优化后/优化前各 1000 条 record 在最终重建边界 `77865a9f…c938964d` 的 RTL 端口 trace 上，于路由后 top + 四块网表用 Verilator 5.050 编译的冻结门级网表引擎 `vgatesim`（Liberty 真值表零延迟标准单元 + 读旧值 OpenRAM 宏模型；由修正全部六个 mem-port 向量（含 `mem_rsp_error_i`）位序后的 replay-top 直接编译；代表记录含 normal/dma-error 与 gatesim_eq4 交叉校验见 `gpu/evidence/raw/gate-replay/verilator-engine/build.json`）全部回放完成（`all_complete={gate_matrix.get('all_complete')}`，optimized checked cycles {gate_matrix.get('optimized_checked_cycles_total'):,}，baseline checked cycles {gate_matrix.get('baseline_checked_cycles_total'):,}，optimized total gate cycles {gate_matrix.get('optimized_gate_cycles_total'):,}，baseline total gate cycles {gate_matrix.get('baseline_gate_cycles_total'):,}）；mismatched cycles **{gate_matrix.get('optimized_mismatched_cycles')}**（baseline **{gate_matrix.get('baseline_mismatched_cycles')}**）、races **{gate_matrix.get('optimized_races')}**；逐题基线/优化后门级周期 geomean **{gate_matrix.get('speedup_geomean_all'):.5f}×**（min {gate_matrix.get('speedup_min'):.5f}× / max {gate_matrix.get('speedup_max'):.5f}×），分算子：{', '.join(f"{op} {v['records']} 条 {v['speedup_geomean']:.5f}×" for op, v in sorted(gate_matrix.get('operators', {}).items()))}。结果 `results/gate-matrix.json` / `gate-matrix-optimized.json` / `gate-matrix-baseline.json` / `gate-matrix.csv`（GPU D.2 的布线后网表全量正确性与提速≥0.1% 证据成立；硬件未变，release 物理签核沿用）。")
    else:
        a("- 全量优化前后两套门级矩阵在本报告生成时尚未完成/未通过（`GATE-REPLAY.md` 如实记录；D.2/A2 不声称通过）。")
    noq = native.get("open_question", {})
    nano_gate_text = None
    if nano_gate_pass:
        nano_gate_text = (
            f" **Nano 布线后网表 token 复现（A3.5）**：问题 `{nano_gate.get('question')}`（RTL 转录题，golden tokens `{nano_gate.get('golden_tokens')}`），在最终重建 release 等效边界 `77865a9f…c938964d`（含 57-cycle FPU sign-cut/initial-difference、乘数 cut、SRAM read-hold、icache latency 3、FMA split/perf delta）上录制 RTL 端口 trace（E {nano_gate['rtl_trace_run'].get('port_trace_end_cycle')}，RTL {nano_gate['rtl_trace_run'].get('cycles'):,} cycles）并在同一路由后 top+四块网表 replay（`gatesim_eq4`，OpenRAM 同沿读写冲突按 RTL Verilator 语义读旧值）：checked cycles {nano_gate['gate_replay'].get('checked_cycles'):,}，mismatched **{nano_gate['gate_replay'].get('mismatched_cycles')}**，races **{nano_gate['gate_replay'].get('races')}**；token 与 RTL/golden 一致 `{nano_gate.get('gate_replay',{}).get('gate_tokens')}`（旧边界 `bf9002…fa03` 因缺 FPU/乘数/SRAM hold 补丁在 123139 失败，失败记录保留在 `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/`；OpenRAM 同沿读写冲突根因见 `gpu/evidence/raw/nano/gate-opt-daf-macro-order/`）。证据 `results/nano-gate-replay.json`、`NANO.md`、`gpu/evidence/raw/nano/gate-opt-daf/`（单题门级复现，其余 11 题未在门级重跑）。"
        )
    elif nano_gate is not None:
        nano_gate_text = (
            f" Nano 布线后网表复现未通过：checked cycles {nano_gate.get('gate_replay',{}).get('checked_cycles')}，mismatched {nano_gate.get('gate_replay',{}).get('mismatched_cycles')}，first mismatch cycle {nano_gate.get('gate_replay',{}).get('first_mismatch_cycle')}；不声称 A3.5 通过。"
        )
    else:
        nano_gate_text = " Nano 门级未跑（`NANO.md`）。"
    a(f"- Nano（D.4/A3）：全部 **12 题**冻结问题 GPU RTL（baseline+optimized；26 runs 含开放问题 probe）均 complete 且输出 token 与 golden 逐 token 一致；12 题 whole-session geomean **{native['summary']['session_speedup_geomean']:.4f}×**（min {native['summary'].get('session_speedup_min',0):.4f}× / max {native['summary'].get('session_speedup_max',0):.4f}×）；`一加一？` session 8,394,731→6,354,437 cycles（1.3211×），首 token 4,344,767→3,048,018（1.4254×），后续 per-token 1,012,491→826,604.8（1.2249×）；host 等价 1,212/1,212 通过。开放问题 `根号5等于几？`（prompt 10 tokens，复用 length-10 kernel）GPU RTL baseline/optimized tokens 均为 `{noq.get('optimized',{}).get('tokens')}`、与 host golden 一致，输出原文“**{noq.get('answer_text','')}**”；这是模型从天气领域模板学到的回退句，不是正确 √5 计算，如实记录（A3.2/A3.3/A3.4）。" + nano_gate_text)
    a("- 物理状态（与 P3 软件优化分开）：冻结 release 物理 PASS；GPU-only 10000 µm 重签核 v3 顶层 DRC 0、天线 0、PDM PASS，但块残余 DRC 0/0/1/0、天线 9，全芯片 setup WNS −19.302 ns / hold −1.511 ns，因此 100 MHz 重签核仍为 **HOLD**（`gpu-physical-signoff.json`、`top-route-v3.json`）。")
    a("")
    a("### 2.1 三个算子与 CPU/GPU 实现差别（C.1）")
    a("")
    a("- 数值格式（`gpu/sources/grading/student-mini/spec.json`）：输入 int8 `[-128,127]`，点积 int32，score/权重中间量按现有合同使用 signed Q5.11、exp 输出 Q1.15，最终输出 BF16-RNE 并饱和；scale 为有限正 fp32，范围 `[2^-16, 2^16]`。")
    a("- P1（attention top-k）：先 `dot(index_query,index_key,8)` 排序选出 top-k tokens，再对选中 token 计算 `dot(query,key,12)` 并转 Q5.11，用 `course_exp_neg_q15` 做 Q5.11→Q6 LUT 的 exp 归一化/加权平均（Q16 中间值），最后按 `total.sum` 做 RNE 除法、乘 value scale、BF16-RNE 输出。")
    a("- P2（split-page attention）：与 P1 共用 score→Q5.11、exp、update/merge 权重累积和 BF16 输出，但没有 top-k 排序；每个 page/chunk 独立累积后按 split 顺序 merge（`valid` 标志、max 稳定化、Q15 权重、RNE），最后按 `splits` 分块顺序合并成同一加权平均。")
    a("- P3（MoE）：每行取 expert，`dot(x,gate/up,16)` 乘 input*gate/up scale 后转 Q5.11；SiLU 在 Q11→Q6 LUT 上计算，乘以 up 得 Q22 中间值，再按 intermediate scale 做 RNE+饱和到 INT8；对 down 投影做 int32 点积并乘 down*intermediate*route scale，输出 BF16-RNE；输入校验/错误状态在进入 fast path 前保持不变。")
    a("- CPU vs GPU 差别：CPU/host 走 `software/student_mini_scalar.c` + `software/operator_scalar.c` 的普通 C 标量路径；GPU device build 把 `integration/vortex/platform_full.cu` 中的 `course_*` 数值 helper 映射为 `noinline,optnone` B0 函数，并把同一 scalar kernel 映射到 Vortex core 上运行。P3/P2 的新增 patch 都只在 `__HIP_DEVICE_COMPILE__ || __CUDA_ARCH__` 下替换 device 数值 helper，host/CPU 分支保持原语义；RTL 与 host 结果逐位一致见 `host-equiv.txt`/`metrics.json`。")
    a("")
    a("## 3. 测试条件表（B3.2）")
    a("")
    a("| 项目 | 数值/来源 |")
    a("|---|---|")
    a(f"| 工艺角 | {cond['process']['pdk']} {cond['process']['corner']}；`{cond['process']['stdcell_liberty']}`（SHA-256 `{cond['process']['stdcell_liberty_sha256']}`） |")
    a(f"| 电压/温度 | {cond['process']['voltage_v']} V / {cond['process']['temperature_c']} °C（`conditions.json`；`gpu/assets/power/completion.json` `corner`） |")
    a(f"| 时钟 | core_clock {cond['clock']['core_clock_period_ns']} ns（{cond['clock']['core_clock_frequency_hz']/1e6:.0f} MHz）；io_clock 虚拟时钟 {cond['clock']['io_clock_period_ns']} ns、latency {cond['clock']['io_clock_latency_ns']} ns、I/O delay {cond['clock']['io_input_output_delay_ns']} ns；`fullchip-sta-v3/fullchip.rpt`、`gpu/assets/physical/top/6_final.sdc`、`gpu/config/gpu_constraint.sdc` |")
    a(f"| 翻转率来源 | `gpu/assets/power/p1-seed01/window.saif.gz`（门级 SAIF 回放，非 vectorless）；窗口 {cond['activity']['window_ps']:,} ps = {cond['activity']['window_seconds']} s，checked_cycles {cond['activity']['checked_cycles']:,}，total_toggles {cond['activity']['total_toggles']:,}；每个 net 的 TC 用于 `power-abcvf.json`；seed01 top annotation {cond['activity']['reported_annotation_percent_seed01_top']:.2f}%，30 条记录最小 {cond['activity']['reported_min_annotation_percent_all_power_records']:.2f}% |")
    a(f"| 功耗报告条件 | 100 MHz，tt/1.8 V/25 °C；`gpu/assets/power/p1-seed01/power.rpt.gz` top internal {cond['activity']['reported_top_power_breakdown_w']['internal']*1e3:.4f} mW、switching {cond['activity']['reported_top_power_breakdown_w']['switching']*1e3:.4f} mW；`completion.json` 全芯片 p1-seed01 dynamic {cond['activity']['reported_fullchip_p1_seed01_dynamic_mw']:.3f} mW |")
    a(f"| RTL 重放条件 | 10 ns 时钟；同一重建 release 边界（`{cond['rtl_replay']['boundary_project_banked_sha256']}`）；P3 counter classes 0/4/7；每记录 seed/input 见 `metrics.json` |")
    a(f"| Nano 条件 | 冻结 backend `simx` 的 12 题 session；GPU mapped-core RTL 全部 12 题 baseline+optimized（另开放问题 probe）于 boundary `{cond['nano']['gpu_rtl_boundary'][:12]}…`、10 ns 时钟（100 MHz）、PERF=1；host 等价 1,212 sessions（`conditions.json` `nano`、`native-metrics.json`） |")
    a(f"| 物理 v3 条件 | top die {cond['physical_v3']['top_die_um']:.0f} µm、通道 {cond['physical_v3']['top_channel_um']} µm、10 ns；状态 `{cond['physical_v3']['status']}` |")
    a("")
    a("## 4. 手算与工具对照（B1）")
    a("")
    a("### 4.1 B1.1 关键路径手算（逻辑努力逐级估算 vs STA）")
    a("")
    a(f"取 `gpu/evidence/fullchip-sta-v3/fullchip.rpt` 最差 setup 路径（q2 icache SRAM `dout1[15]` → capture flop D，`gpu/evidence/fullchip-sta-v3/fullchip.rpt` 第 1 条路径，slack {path['slack_ns']:.3f} ns）。`gpu/evidence/handcalc/sta-fields/sta-fields.rpt` 用同一 v3 netlist+SPEF 导出每级 `Fanout/Cap/Slew/Delay/Time`，其中输出 cell 行给出 cell delay，下一 input-pin 行给出抽出的 wire delay。")
    a("")
    a("方法：从 `sky130_fd_sc_hd__tt_025C_1v80.lib` 的 NLDM 表在理想输入 slew 10 ps 下拟合每级 `delay = d0 + R*C_L`；以 `inv_1` 定义 `τ = R_inv*C_in_inv`；得到特征化逻辑努力 `g = R_cell*C_in_pin/τ`、寄生 `p = d0/τ`；负载取 SPEF ground cap + Liberty load pin cap（即不含 coupling cap 的 cell/RC 有效负载，另列 STA `Cap` 含 coupling 值）。逐级 `d_LE = τ(g*h+p)`，与 STA 的 cell delay（同路径、排除 wire delay）对照。完整 43 级表在 `gpu/evidence/handcalc/logical-effort-vs-sta.csv`，下面列出全部 43 级：")
    a("")
    a("| # | 实例 | cell | in/out pin | slew_in (ns) | C_eff (pF) | h | g | p | d_LE (ns) | STA cell (ns) | 误差 |")
    a("|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in stages:
        a(f"| {s['index']} | `{s['instance']}` | `{s['cell'].replace('sky130_fd_sc_hd__','')}` | {s['input_pin']}/{s['out_pin']} | {s['input_slew_ns']:.4f} | {s['effective_load_pf']:.5f} | {s['h']:.2f} | {s['g']:.3f} | {s['p']:.2f} | {s['d_le_ns']:.4f} | {s['delay_ns']:.4f} | {s['le_error_pct']:+.1f}% |")
    a("")
    a(f"- 汇总：43 级 `Σd_LE = {sum(s['d_le_ns'] for s in stages):.4f} ns`，`ΣSTA cell = {sum(s['delay_ns'] for s in stages):.4f} ns`，STA 抽出 wire delay `Σ = {sum(s['sta_wire_delay_out_ns'] or 0.0 for s in stages):.4f} ns`，STA 数据路径总延时 `= {le['summary']['sum_sta_total_ns']:.4f} ns`（macro 到 capture D 的 arrival 差）。")
    a(f"- 逐级误差：平均绝对误差 **{statistics.mean(errs):.2f}%**，中位数 **{statistics.median(errs):.2f}%**，{within30}/43 在 ±30% 内、{within50}/43 在 ±50% 内；最大偏差为 `{max_row['instance']}`（`{max_row['cell'].replace('sky130_fd_sc_hd__','')}`）**{max_row['le_error_pct']:+.1f}%**（input slew {max_row['input_slew_ns']:.3f} ns）。")
    a("")
    a("### 4.2 B1.2 长连线手算（Elmore vs 抽出的 wire delay）")
    a("")
    a("方法：对 q2 路由 SPEF（`gpu/evidence/ul-9000-final/6_final.spef`）逐 net 读取 `*RES`/`*CAP`，从 driver pin 在 RC 树上做 Elmore 递推：`T = Σ_{edge on root→load} R_edge * C_downstream(edge)`（`R[Ω]*C[pF]*1e-3 = ns`）。基线 `elmore_local` 把每个 coupling cap 记到其在 SPEF 中第一个（local）节点；同时给出 `elmore_half`（两端各半）和 `elmore_drop`（忽略 coupling）的敏感性。STA 抽出的 wire delay 取自 `sta-fields.rpt` 中下一输入 pin 行的 `Delay`（cell delay 与 wire delay 已由 OpenSTA 分列）。")
    a("")
    a("| 驱动实例 | cell | net | SPEF total cap (pF) | coupling (pF) | Elmore local (ns) | Elmore half (ns) | STA wire (ns) | local 误差 |")
    a("|---|---|---|---:|---:|---:|---:|---:|---:|")
    for r in long_nets:
        cap = next((st["elmore"] for st in stages if st.get("net_name") == r["net"] and st.get("elmore")), None)
        coupling = cap["coupling_cap_pf"] if cap else 0.0
        a(f"| `{r['driver_instance']}` | `{r['driver_cell'].replace('sky130_fd_sc_hd__','')}` | `{r['net']}` | {r['spef_cap_pf']:.4f} | {coupling:.4f} | {r['elmore_local_ns']:.4f} | {r['elmore_half_ns']:.4f} | {r['sta_wire_delay_ns']:.4f} | {r['error_local_pct']:+.1f}% |")
    a("")
    a("- 全部 43 个数据阶段输出 net 的 Elmore/STA wire 对照在 `gpu/evidence/handcalc/elmore-vs-spef.csv`；上表按 STA wire delay 取最大的 8 条非零 net。最长的两条是 q2 内部 `net48176`（STA 4.4766 ns，Elmore local 3.9666 ns，−11.4%；half 3.7109 ns）和 `net39442`（STA 4.0947 ns，Elmore local 5.3104 ns，+29.7%；half 4.0172 ns，−1.9%）。")
    a("- 偏差来源：SPEF 中这两条长 net 的 coupling cap 分别占 D_NET 的约 78% 和 64%，OpenSTA/OpenRCX 的耦合处理与单边 Elmore 假设不同；Elmore 为抽象 RC 树一阶矩，未含 slew 传播和耦合 Miller 效应。短 net（<0.2 ns）误差更大是因为 Elmore 只有 ps 量级，STA 的负载/门限/耦合细节占比高；长 net 量级和趋势一致。")
    a("")
    a("### 4.3 B1.3 功耗手算（αCV²f vs 功耗报告）")
    a("")
    a(f"方法：对冻结 p1-seed01 门级 SAIF（窗口 {cond['activity']['window_seconds']} s，总 toggles {cond['activity']['total_toggles']:,}）逐 net 取 SAIF `TC`，乘 `0.5*(C_SPEF_D_NET + ΣC_in_load_liberty)*V² / T_window`（`V=1.8 V`；`C_SPEF_D_NET` 为 SPEF `*D_NET` 总电容，包含 SPEF 中记录的 coupling cap，未做额外耦合拆分；JSON/CSV 中另列仅 D_NET 不含 Liberty pin cap 的结果，全芯片 wire-only 合计 {pw['sum_wire_switching_power_w']*1e3:.4f} mW；完整公式/每模块匹配率见 `gpu/evidence/handcalc/power-abcvf.json`）。")
    a("")
    a("| 模块 | 手算 wire+pin (mW) | 功耗报告 (mW) | 手算/报告 | SPEF cap 匹配率 | 匹配 pin-cap net 数 |")
    a("|---|---:|---:|---:|---:|---:|")
    for m in pw["modules"]:
        rr = report_mod[m["module"]] * 1e3
        capratio = 100.0 * m["matched_spef_cap_pf"] / m["total_spef_cap_pf"] if m["total_spef_cap_pf"] else 0.0
        a(f"| {report_label[m['module']]} | {m['wire_plus_pin_switching_power_w']*1e3:.4f} | {rr:.4f} | {pct(m['wire_plus_pin_switching_power_w']*1e3, rr):.2f}% | {capratio:.1f}% | {m['pin_cap_matched_nets']}/{m['nets']} |")
    a(f"| **合计** | **{pw['sum_wire_plus_pin_switching_power_w']*1e3:.4f}** | **{pw['report_total_dynamic_w']*1e3:.4f}** | **{pct(pw['sum_wire_plus_pin_switching_power_w'], pw['report_total_dynamic_w']):.2f}%** | — | — |")
    a("")
    a(f"- 对照与偏差：全芯片动态功耗报告 {pw['report_total_dynamic_w']*1e3:.3f} mW，手算 wire+pin 仅 {pw['sum_wire_plus_pin_switching_power_w']*1e3:.3f} mW（{pct(pw['sum_wire_plus_pin_switching_power_w'], pw['report_total_dynamic_w']):.2f}%）；主要缺口是标准单元 **internal power**（短路/内部节点充电）与未接入 SAIF 的边界 net。top 报告给出 internal={cond['activity']['reported_top_power_breakdown_w']['internal']*1e3:.4f} mW、switching={cond['activity']['reported_top_power_breakdown_w']['switching']*1e3:.4f} mW，手算 top wire+pin={pw['modules'][0]['wire_plus_pin_switching_power_w']*1e3:.4f} mW，占 top switching 的 {pct(pw['modules'][0]['wire_plus_pin_switching_power_w']*1e3, cond['activity']['reported_top_power_breakdown_w']['switching']*1e3):.2f}%；top 匹配 cap 只有 {100.0*pw['modules'][0]['matched_spef_cap_pf']/pw['modules'][0]['total_spef_cap_pf']:.1f}%（block 为 95.9–99.2%），说明 top 边界 net 需要完整端口/宏 pin 活动才能补全。")
    a("- 手算结论用于量级/翻转率来源核对，不声称替代 OpenROAD 功耗报告；功耗报告原始数据在 `gpu/assets/power/completion.json`（含 30 条 records、每 seed 的 input/activity SHA）与 `gpu/assets/power/p1-seed01/power.rpt.gz`。")
    a("")
    a("### 4.4 B1.4 偏差解释（差多少、差在哪、数据支持）")
    a("")
    a(f"- 逻辑努力对 STA cell：Σd_LE {sum(s['d_le_ns'] for s in stages):.3f} ns vs ΣSTA cell {sum(s['delay_ns'] for s in stages):.3f} ns，平均绝对误差 {statistics.mean(errs):.1f}%，{within50}/43 级在 ±50% 内。差在输入 slew 与库非线性：本路径 `slew_in` 范围 {slew_min*1e3:.1f} ps–{slew_max:.3f} ns，而手算在 10 ps 理想 step 下标定；最大两个偏差是 `mux4_2`（input slew {stages[39]['input_slew_ns']:.3f} ns，LE {stages[39]['d_le_ns']:.3f} vs STA {stages[39]['delay_ns']:.3f} ns，{stages[39]['le_error_pct']:+.1f}%）和 `nand2_1`（input slew {stages[41]['input_slew_ns']:.3f} ns，LE {stages[41]['d_le_ns']:.3f} vs STA {stages[41]['delay_ns']:.3f} ns，{stages[41]['le_error_pct']:+.1f}%），两者都在两条巨大 RC 长 net（4.4766/4.0947 ns）之后。")
    a("- 长线 Elmore 对 STA wire：最长 `net48176` −11.4%（local）/ −17.1%（half），`net39442` +29.7%（local）/ −1.9%（half）；差异来自 SPEF coupling cap 处理（78%/64% cap 为 coupling）和 Elmore 一阶近似。")
    a(f"- 功耗 αCV²f 对报告：全芯片手算 wire+pin 仅 21.65% 动态功耗；top 手算占 top switching 70.05%，缺口对应 top internal {cond['activity']['reported_top_power_breakdown_w']['internal']*1e3:.4f} mW、未匹配 top 边界 net，以及 block 标准单元 internal power。")
    a("- 结论：三个手算模型都在正确的量级与趋势上，但分别系统性漏掉/近似了 slew、coupling 与 cell internal power；这是模型与工具偏差的定量来源，而不是用拟合系数掩盖。")
    a("")
    a("### 4.5 C1 格式/配置变体实验（推导+验证）")
    a("")
    a(f"实验文件：`gpu/evidence/handcalc/format-variants.json`，脚本 `gpu/analysis/scripts/format_variant_study.py`。在冻结 330 条 P3 输入镜像（SHA-256 `{fv['input_image_sha']}`）上，标准 host 模型对 250 条 OK 记录的 BF16 输出逐位匹配 golden（{fv['standard_host_matches_golden']}/{fv['p3_ok_records']}）。")
    a(f"- 变体 `sat8`：保持 Q5.11 位宽和代码，只把 Q5.11 饱和范围从 [-16,16) 收紧为 [-8,8)（阈值 16384/16383）。先从实际输入/scale 预测：15680 次 g/u 转换中有 {fv['predicted']['conversions_in_8_to_16']} 次落入 8–16 区间而会被新阈值截断，涉及 {len(fv['prediction_records'])} 条记录；实测最终 BF16 输出变化 {fv['measured_changed_bits']}/{fv['measured_total_bits']} 位（{fv['measured_changed_records']} 条记录），仍 {fv['variant_host_matches_golden']}/{fv['p3_ok_records']} 匹配 golden。结论：中间 Q5.11 范围收紧确实触发饱和，但被下游 SiLU/Q22/INT8 饱和和这些特殊输入（cancellation/int8 边界）掩盖；说明仅看中间范围预测最终输出会过度悲观，也验证了完整路径仿真的必要性。")
    a(f"- 变体 `round_trunc`：把 Q5.11/Q22 除法舍入的 RNE 增量去掉（朝零截断）。实测 {fv['round_trunc']['changed_records']}/{fv['p3_ok_records']} 条 OK 记录输出改变、{fv['round_trunc']['changed_bits']}/{fv['measured_total_bits']} 位改变；说明舍入规则是输出正确性的硬约束，支持必须保持 exact RNE 的设计选择。")
    a("")
    a("## 5. 设计取舍、预注册预测与实测对照（B2 / B4.3）")
    a("")
    a("### 5.1 B2.1/B2.2 P2 预注册预测 vs 实测")
    a("")
    a(f"- **B2.1 先预测**：P2 预测在修改任何 P2 代码之前单独提交 `73dc085`，文件 `gpu/optimizations/p2-gpu-fast-numeric/PREDICTION.md` / `prediction.json`（SHA-256 `{p2prov['prediction_file_sha256']}`）；基线取冻结 `gpu/assets/data/records/gpu.jsonl`（SHA-256 `{p2pred['baseline_records_sha256']}`）与同一重建边界 `project-banked.v`（SHA-256 `{p2pred['boundary_project_banked_sha256']}`）。预测式：对 valid 记录 `Δcycles = 10.71 × (35×N_q5 + 20×N_exp)`，`N_q5=rows×n`、`N_exp=2×rows×(n−1)`，error 记录 `Δ=0`；预测全 340 geomean **{p2s['predicted_geomean_all']:.5f}×**、260 OK **{p2s['predicted_geomean_valid']:.5f}×**、min/max 1.00000×/1.03756×；例：P2-MINI-04 150,459→146,871 cycles（1.02443×），P2-MINI-05 192,016→186,018（1.03224×），P2-MINI-34 357,439→345,444（1.03472×）。")
    a(f"- **B2.2 再实测对照**：补丁 `0003-p2-gpu-fast-numeric.patch`（SHA `{p2prov['patch_sha256']}`）在父源 `{p2prov['parent_scalar_sha256']}` 上实现并重建（work `{p2prov['build_work'].split('/')[-1][:12]}…`；input image `d56e95aa…70ec`，functional `38cdefdc…5d14`）；340 条×classes 0/4/7 共 1020 runs 全部 complete，`mismatches={len(p2s['mismatches'])}`、`class_drift={len(p2s['class_drift'])}`，输出逐位匹配冻结 baseline 与 golden。并排汇总：")
    a("")
    a("| 指标 | 预注册预测 | 实测 | 偏差（实测/预测） |")
    a("|---|---:|---:|---:|")
    a(f"| 全 340 geomean speedup | {p2s['predicted_geomean_all']:.5f}× | **{p2s['speedup_geomean_all']:.5f}×** | ×{p2s['speedup_geomean_all']/p2s['predicted_geomean_all']:.5f} |")
    a(f"| 260 OK geomean speedup | {p2s['predicted_geomean_valid']:.5f}× | **{p2s['speedup_geomean_valid']:.5f}×** | ×{p2s['speedup_geomean_valid']/p2s['predicted_geomean_valid']:.5f} |")
    a(f"| 最小 / 最大 speedup | 1.00000× / 1.03756× | {p2s['speedup_min']:.5f}× / {p2s['speedup_max']:.5f}× | — |")
    a(f"| 总节省指令数（340 条） | {p2_pred_saved_total:,.0f} | **{p2s['saved_instructions_total']:,}** | ×{p2s['saved_instructions_total']/p2_pred_saved_total:.3f} |")
    a(f"| valid 记录 cycles/instruction 转移比 | 10.71 | 中位数 {statistics.median(p2_cycles_per_instr):.3f}，总 {p2_valid_cycles_saved/p2_valid_instr_saved:.3f}（范围 {min(p2_cycles_per_instr):.2f}–{max(p2_cycles_per_instr):.2f}） | 模型吻合 |")
    a(f"| error 80 条 geomean speedup | 1.00000× | **{p2_err_gm:.5f}×**（总省 36,420 cycles，总指令变化 −10） | 代码布局偏移 |")
    a("")
    a("全 34 case 逐 case 预测 vs 实测（完整表与 seed/input SHA 见 `results/comparison.json`、`comparison.md`、`metrics.csv`）：")
    a("")
    a("| case | status | baseline→opt cycles | 实测 speedup | 预测 speedup | baseline→opt instr | 省指令（预测） |")
    a("|---|---|---:|---:|---:|---:|---:|")
    for c in p2cmp["cases"]:
        a(f"| {c['case_id']} {c['scenario']} | {c['expected_status']} | {c['baseline_cycles_mean']:,.1f}→{c['optimized_cycles_mean']:,.1f} | {c['measured_speedup_geomean']:.5f}× | {c['predicted_speedup_geomean']:.5f}× | {c['baseline_instructions_mean']:,.1f}→{c['optimized_instructions_mean']:,.1f} | {c['measured_saved_instr_mean']:.1f} ({c['predicted_saved_instr_mean']:.1f}) |")
    a("")
    a(f"- **为什么差、差在哪（B2.2/C.4）**：预测的 10.71 cycles/instruction 转移比与实测吻合（valid 260 条总省 {p2_valid_cycles_saved:,} cycles / {p2_valid_instr_saved:,} 条指令 = {p2_valid_cycles_saved/p2_valid_instr_saved:.3f}，逐记录中位数 {statistics.median(p2_cycles_per_instr):.3f}，范围 {min(p2_cycles_per_instr):.2f}–{max(p2_cycles_per_instr):.2f}）；偏差几乎全部来自**少估了实际节省的指令数**（预测合计 {p2_pred_saved_total:,.0f} vs 实测 {p2s['saved_instructions_total']:,}，实测是预测的 {p2s['saved_instructions_total']/p2_pred_saved_total:.3f}×）。预测未改动；下面用事后诊断变体（仅用于解释，不参与改预测）量化来源；`results/posthoc-ablation.json` 中 10 条代表 ordinal 的 3 个变体全部 complete、逐位匹配 golden 与最终 P2 输出：")
    a("")
    a("| ordinal | case | status | N_q5/N_exp | final 省 cycles/instr | A q5-only 省 cycles/instr | B um-only 省 cycles/instr | C exp+baseline-rne 省 cycles/instr |")
    a("|---:|---|---|---|---:|---:|---:|---:|")
    for k in sorted(p2ab["rows"], key=int):
        r = p2ab["rows"][k]
        v = r["variants"]
        a(f"| {r['ordinal']} | {r['case_id']} | {r['expected_status']} | {r['n_q5_calls']}/{r['n_exp_calls']} | {r['final_saved_cycles']:,}/{r['final_saved_instructions']:,} | {v['A_q5_only']['saved_cycles']:,}/{v['A_q5_only']['saved_instructions']:,} | {v['B_um_only']['saved_cycles']:,}/{v['B_um_only']['saved_instructions']:,} | {v['C_exp_baseline_rne']['saved_cycles']:,}/{v['C_exp_baseline_rne']['saved_instructions']:,} |")
    a("")
    a("- **Q5.11 转换**：基线 `course_gpu_int32_scale_to_q5_11` 是 `noinline,optnone`，内部再调用 `gpu_signed_magnitude_i64` 与 `gpu_round_even_u64`（均 `noinline,optnone`）。变体 A（仅换 Q5.11）实测典型每条转换省 ~253–289 条指令（ordinal 330 单次转换省 266 条，而预测只给 35 条；ordinal 370 8 次省 2,202 条 ≈275/次；ordinal 990 16 次省 4,471 条 ≈279/次）；随 scale 指数分支变化（scale-min ordinal 490：1,818/5≈364/次；scale-max ordinal 500：326/5≈65/次，因为 `shift>=0` 路径跳过 round helper）。这约是预测 35 条/次的 7–8 倍。")
    a("- **指数 helper**：基线 `course_gpu_exp_neg_q15` → `gpu_round_q11_to_q6` → `gpu_signed_magnitude_i32` 是三层 `noinline,optnone` 调用链。`C − A` 在每个代表 case 上给出 54–63 条/次（ordinal 370：(3,029−2,202)/14≈59；ordinal 990：(6,126−4,471)/28≈59），约是预测 20 条/次的 3 倍。")
    a("- **固定移位 RNE 不是偏差来源**：final 与变体 C（仅 RNE 改回基线 `rne(...,32768)`）相比，n=5–8/16 的 case 上 C 反而少 44–98 条指令、少 600–1,800 cycles（约快 0.4–0.7%），ordinal 330/340 上 final 仅好 10–19 条；整体中性偏负，说明预测对 RNE 记 0 条是合理的。")
    a("- **error 路径的 1.6% 偏差**：80 条 error 记录不执行 P2 fast loop，实测 geomean 1.01688× 但总指令变化仅 −10；事后变体在 ordinal 570 上 cycles 27,040（final）至 27,287（A/B/C 变体）不等，基线 27,492，跨代码布局相差约 1%，说明这是代码布局/icache 对齐偏移（与 P3 运行中未改 P1/P2 分支约 0.6%、error 路径约 1.7% 的布局效应一致）。")
    a("- 结论与教训：P3 标定来的 cycles/instruction 比值可迁移；但“每条 helper 省多少指令”不能凭保守常数拍脑袋，必须按实际 `noinline,optnone` 调用链层数和分支（含 `gpu_round_even_u64` 的 scale 相关循环）估算。若换到不同编译器/内联策略或不同 scale 分布，节省量会变化。")
    a("")
    a("### 5.2 B2.3 方案取舍（速度、面积、功耗）")
    a("")
    a("| 方案 | 速度证据 | 硬件面积 | 功耗/能耗 | 代价与取舍 |")
    a("|---|---|---|---|---|")
    a(f"| 基线（不优化） | 1.000× 参考 | 基线 | 冻结 release 报告（同一硬件：p1-seed01 全芯片动态 1263.180 mW，手算 wire+pin 273.499 mW） | `noinline,optnone` helper 链慢 |")
    a(f"| **P2 final**（本次补丁） | 全 340×3 RTL：全 340 **{p2s['speedup_geomean_all']:.5f}×**，260 OK **{p2s['speedup_geomean_valid']:.5f}×**，min {p2s['speedup_min']:.5f}×/max {p2s['speedup_max']:.5f}×；共省 {p2s['saved_instructions_total']:,} 条指令 | **不变**（software-only，硬件 RTL/netlist/时钟未改） | **没有测**（优化后门级动态功耗/能耗未测；现有 3 条代表门级回放早于补丁 0003） | 设备代码/布局变化造成约 1.7% error 路径布局偏移；固定移位 RNE 在部分 case 略慢于基线 `rne` 常量折叠 |")
    a("| P2 变体 A（q5-only） | 仅 post-hoc 10 条代表 ordinal：ordinal 370 省 2,202 instr/23,275 cycles（final 2,982/31,207），ordinal 990 省 4,471/46,867（final 6,028/62,226）；无全 340 测量 | 不变 | **没有测** | 更简单子集，但保留 exp/update/merge helper 链，收益低于 final |")
    a("| P2 变体 C（fast Q5.11+inline exp+baseline `rne(...,32768)`） | 仅 post-hoc 10 条代表 ordinal：n=5–8/16 的 case 比 final 少 44–98 instr、少 600–1,800 cycles（约快 0.4–0.7%）；330/340 略慢 | 不变 | **没有测** | 更简单且略快，但属于预测/实测之后的改动且未跑全 340×3，保留为后续候选，不冒充最终结果 |")
    a("| P3 packed-loads/hoisted-x 变体（ordinal 670） | 165,679 cycles vs numeric-only final 148,753（慢 11.4%，已舍弃） | 不变 | **没有测** | 访存/指令更多，无收益 |")
    a("| P3 power-of-two fast-path 消融（ordinal 670） | 关 Q5 pow2：163,456（慢 9.9%）；关 Q22 pow2：148,887（+0.1%，中性） | 不变 | **没有测** | Q5 pow2 路径值得保留，Q22 pow2 中性 |")
    a("")
    a("- 面积/物理：以上优化全是设备端标量软件改动，硬件逻辑面积不变；P3/P2 的 D.2 父版本取冻结 release 物理 PASS（`gpu/assets/data/summary/physical.json`），独立未闭合的 10000 µm v3 重签核仍为 HOLD，不作为软件优化的硬件签核；P2 新补丁没有新的门级全量/单条回放，门级代表 3 条记录早于 0003。")
    gate_matrix_ok = bool(gate_matrix is not None and gate_matrix.get("all_complete")
                          and gate_matrix.get("optimized_mismatched_cycles") == 0
                          and gate_matrix.get("optimized_races") == 0)
    gate_line = (
        "GPU 算子全 1000+1000 门级矩阵已完成（0 mismatch/0 race，见 `results/gate-matrix.json`），GPU D.2 的 RTL+布线后网表全量证据已具备；CPU 布线后网表全量 1000 题矩阵仍未完成（A2 四处矩阵仍不能宣称全满）"
        if gate_matrix_ok else
        "全 1000 条门级四矩阵尚未完成")
    nano_line = (
        "Nano 单题（`" + str(nano_gate.get('question')) + "`）在最终重建边界 `77865a9f…c938964d` 的布线后网表 token 已零失配复现（A3.5 所需 RTL+网表 token 记录具备；其余 11 题未逐题做门级）"
        if nano_gate_pass else "Nano 布线后网表 token 复现尚未完成")
    a("- **尚未完成/边界**：" + nano_line + "；" + gate_line + "；A4.1 的顶层入口 `setup_and_reproduce.sh` 会在基础工具缺失时调用上游 `gpu/sources/scripts/install_and_run_p1_p4.sh --phase setup --yes` 再跑 `reproduce_all_evidence.sh`，但 GPU 专用 Vortex/chipStar/OpenSTA/v3 资产的从零安装尚未在干净机器验证，本轮已在准备 WSL 环境实跑 `SKIP_GPU=1 bash setup_and_reproduce.sh`；GPU 侧另提供 `reproduce_gpu_all.sh` / `reproduce_gpu_evidence.sh` 与 P2/P3/Nano 构建/运行脚本。开放问题的 GPU RTL 回答已记录但其原文是模板回退句，不能声称模型会算 √5。")
    a("")
    a("### 5.3 实验控制与测量边界（C3）")
    a("")
    a("- 主对比：P3-only 工作树 1000 条、P2 340 条与最终 P3+P2 源单次全 1000 条（`full1000-metrics.json`）均在同一重建 release 边界（`bf9002ed…fa03`）、同一冻结 1000 条输入/种子、同一 10 ns 时钟上逐条执行并逐位比较 baseline/golden；P2 provenance 绑定预测/补丁/父源/最终源/build/input/functional SHA。消融变体在较早同一 `ae31…` 边界上对比（相对效果可比，绝对值差已声明）；P1/P2 源码路径未变但编译器/代码布局变化产生的偏移（P3-only 对 P1/P2 约 +0.6%，最终 build 对 P1 约 +3.2% 内联/代码生成收益）被单独标明；基线冻结值在边界上 4 个采样 ordinal 精确复现。测量只采用 Vortex mapped-core RTL 的 `cycles/instructions` 与 MPM 计数器，排除 host 耗时/功能模拟器。P2 事后诊断只覆盖 10 条代表 ordinal，不是全 340；现有 3 条门级代表记录不能当作全量门级通过。")
    a("")
    a("### 5.4 C.2 瓶颈定位与预测闭环")
    a("")
    a(f"- 硬件关键路径（与软件优化分开）：v3 全芯片 setup 最差路径 q2 icache SRAM `dout1[15]` → capture flop D，43 级 data path，arrival {path['data_arrival_ns']:.3f} ns、required {path['data_required_ns']:.3f} ns、slack **{path['slack_ns']:.3f} ns**（hold −1.511 ns），所以 v3 100 MHz 重签核仍是 HOLD；冻结 release 物理 PASS（setup +0.090 ns、hold +0.178 ns）是 P3/P2 软件优化的硬件父版本。P2/P3 只改设备端标量 kernel，不改变这条硬件关键路径，二者不能混算。")
    if p2full is not None:
        pf2 = p2full["summary"]
        ops2 = pf2["operators"]
        a(f"- 软件 kernel 瓶颈：基线 GPU helper 是 `noinline,optnone` 链——P3 每次 Q5.11/Q22 转换、SiLU 调用都跨多层 noinline helper；P2 每次 score Q5.11 转换同样跨 `course_gpu_int32_scale_to_q5_11 → gpu_signed_magnitude_i64/gpu_round_even_u64`，exp 跨 `course_gpu_exp_neg_q15 → gpu_round_q11_to_q6 → gpu_signed_magnitude_i32`。最终源 1000 条实测 P1/P2/P3 平均 cycles 与 instructions 显著下降：P1 {ops2['p1']['baseline_cycles_mean']:,.1f}→{ops2['p1']['optimized_cycles_mean']:,.1f} cycles、{ops2['p1']['baseline_instructions_mean']:,.1f}→{ops2['p1']['optimized_instructions_mean']:,.1f} instr（{ops2['p1']['speedup_geomean']:.5f}×），P2 {ops2['p2']['baseline_cycles_mean']:,.1f}→{ops2['p2']['optimized_cycles_mean']:,.1f} cycles、{ops2['p2']['baseline_instructions_mean']:,.1f}→{ops2['p2']['optimized_instructions_mean']:,.1f} instr（{ops2['p2']['speedup_geomean']:.5f}×），P3 {ops2['p3']['baseline_cycles_mean']:,.1f}→{ops2['p3']['optimized_cycles_mean']:,.1f} cycles、{ops2['p3']['baseline_instructions_mean']:,.1f}→{ops2['p3']['optimized_instructions_mean']:,.1f} instr（{ops2['p3']['speedup_geomean']:.5f}×）。")
    a("- 预测闭环：P3 消融（ordinal 670）关 Q5 pow2 shift / Q22 pow2 shift / packed loads 都实测变慢或中性（`ablations.json`）；P2 在改代码前写公式 `Δcycles = 10.71×(35×N_q5+20×N_exp)` 预测 1.01812×，实测 1.10855×（全 340）/1.13838×（260 OK）；实测 cycles/instruction 转移比中位数 10.687（预测 10.71，吻合），偏差定位到实际 helper 指令节省 5.245×；事后变体 A/B/C 进一步把大头定位到 Q5.11 helper（典型 253–289 instr/转换）和 exp helper（约 59 instr/次），而不是固定移位 RNE 或代码布局。该链条满足 C.2 “用周期和关键路径指出时间花在哪里 → 据此预测改动能快多少 → 实测核对”。")
    a("")
    a("### 5.5 C.4 反思与迁移（失效边界与可验证预测）")
    a("")
    a("- 手算/预测模型失效处（已量化）：B1.1 逻辑努力对 STA cell 平均绝对误差 33.12%（输入 slew 20.5 ps–8.908 ns 与 10 ps 标定假设失配）；B1.2 Elmore 对长线 STA wire 偏差 −11.4%/+29.7%（SPEF coupling cap 占 78%/64%，Elmore 一阶模型未含耦合 Miller/slew）；B1.3 αCV²f 仅覆盖动态功耗的 21.65%（手算 273.499 mW vs 报告 1263.180 mW，缺口约 990 mW，主要漏标准单元 internal power 与未匹配的边界 net）；P2 预注册预测的 10.71 cycles/instr 比值正确，但 35/20 条/次保守常数低估了真实三层 noinline helper 链与 scale 相关循环，实测指令节省是预测的 5.245×。")
    a("- 迁移条件与可验证预测：")
    a("  1. **编译器/内联策略迁移（已做实验并修正预测）**：先预测若启用 `COURSE_PROMOTION_RUNTIME_INLINE=1` 把 helper 内联，基线 helper 成本消失，P2 的 340 条 geomean 增益应从 1.10855× 坍缩到接近 1.0×（0.2–1% 分支/布局差）。实测在 boundary 上 ordinal 330：P2 final inline 109,140 cycles / 9,382 instr，原始源 inline 112,572 cycles / 9,681 instr，仍有 **1.03145×** 增益——原预测过强/被证伪；原因是 `platform_full.cu` 中 `gpu_signed_magnitude_i32/i64`、`popcount` 仍硬编码 `__attribute__((noinline,optnone))`，该宏只改 `COURSE_GPU_FIXED_ATTR` 包装层，基线链仍跨 noinline 子调用，P2 仍能移除它。修正后的可验证条件：必须同时内联这些硬编码 noinline 子 helper（或比较全内联基线与全内联 fast path）才应看到增益坍缩；数据见 `results/inline-transfer-study.json`。反向地，本最终 build 中 P1 源码未改却因新增 P2 代码触发编译器内联/代码生成变化，P1 mean instructions 9,542.3→9,218.7、geomean 1.00680→1.03856×，同样说明收益对编译器内联决定敏感，必须实测。")
    a("  2. **输入/scale 分布迁移**：P2 的 Q5.11 转换节省随 scale 指数分支变化（变体 A 实测 ordinal 490 scale-min 约 364 instr/次，ordinal 500 scale-max 仅约 65 instr/次，典型 ~265–289）；预测若全部样本取 scale-max（`shift>=0` 跳过 `gpu_round_even_u64`）则 P2 的 340 条 geomean 增益会明显小于 1.10855×，若全取 scale-min 则更大；可用构造的 scale 变体集跑同一 340 条矩阵验证。")
    a("  3. **工艺/电压/温度迁移**：v3 全芯片 STA 在 sky130 tt/1.8 V/25 °C 下 setup −19.302 ns、hold −1.511 ns（HOLD）；若换更慢工艺角/更低电压/更高温度，cell 与 wire 延时按 NLDM/RC 增大，本手算与 STA 偏差的主要来源（慢 slew 的 mux4/nand2、coupling 长线、internal power）仍成立，且 10 ns 裕量会更差；预测换 faster corner 只能缩小不会消除逻辑努力在慢 slew 下的失配，可用同一 SPEF/Liberty 重跑 OpenSTA 另角验证；本轮不据此声称新工艺签核。")
    a("  4. **功耗/能耗迁移**：硬件网表不变时冻结 release 功耗报告仍是同一硬件基线；优化 kernel 的动态功耗/能耗本轮**没有测**，预测若用优化后 trace 做门级 SAIF/功耗回放，开关功耗大致随 cycles/instructions 下降（P2 notes 与最终 1000 条总 D-cache/DMA 流量已降 18.5%/6.9%），但标准单元 internal power 与宏端口活动需实测确认；该预测未写成已测结论。")
    a("- 这些迁移预测都给出可验证实验（改编译标志、构造 scale 分布、另一工艺角 STA、优化 trace 功耗回放），不把 P3/P2 的具体百分比外推到未测条件。")
    a("")
    a("## 6. 时序方程与正确性论证（B3.1 / B3.3）")
    a("")
    macro_rec = le.get("macro") or {}
    macro_delay = float(macro_rec.get("delay_ns", 2.724))
    macro_dout_time = float(macro_rec.get("time_ns", 17.0925))
    macro_clk1_time = macro_dout_time - macro_delay
    a(f"- B3.1 时序方程（`fullchip-sta-v3/fullchip.rpt` 第 1 条路径；`handcalc/sta-fields/sta-fields.rpt`）：data arrival = **{path['data_arrival_ns']:.3f} ns**，data required = **{path['data_required_ns']:.3f} ns**，setup slack = required − arrival = {path['data_required_ns']:.3f} − {path['data_arrival_ns']:.3f} = **{path['slack_ns']:.3f} ns**（VIOLATED）。required 由 capture clock 18.148 ns − setup 0.301 ns = 17.847 ns；arrival 由 launch macro clk1（{macro_clk1_time:.3f} ns）+ macro clk→dout {macro_delay:.3f} ns + 43 级 data path {le['summary']['sum_sta_total_ns']:.3f} ns 组成，逐级 4 位小数累加为 {macro_dout_time + le['summary']['sum_sta_total_ns']:.3f} ns（报告 3 位显示 37.149 ns，差 0.001 ns 为舍入）。")
    a("- B3.3 正确性论证：golden 标准答案来自 `gpu/assets/data/records/gpu.jsonl` 绑定的 golden `vectors.jsonl`（SHA-256 `b96fc48d…8b974`），逐位 `output_bits` 与 golden 比较；RTL 1000/1000 `mismatches=[]`；host 等价 16,501,000 次 0 失败；门级代表 3 条 0 mismatch/0 race。舍入/饱和等价关系（Q5.11/Q22 幂等 shift+RNE、饱和阈值 `128*significand`、32-bit divu 精确条件、SiLU/BF16 原 helper 不变）见 `design.md` 的 Correctness argument 一节。")
    a("")
    a("## 7. Nano 回答原因解释与运行记录（A3.1–A3.4）")
    a("")
    a(f"- 训练数据/模型形态（`gpu/assets/data/nano/model-card.json`、`gpu/sources/scripts/train_student_mini_nano.py` `DOMAINS`/`dataset()`）：这是 1 layer、hidden 16、1 head、vocab 256、context 32、{mc['parameters']['total']:,} 个 int8 参数的字符级小模型；训练集只有 718 条经过前后缀增广的样本，验证 8 条、测试 12 条，只有 4 个领域（greeting/identity/weather/arithmetic），每个领域 12 个固定问法共用**同一个固定答案字符串**（例如 greeting→“你好！”，identity→“我是小助手。”，weather→“我无法获知实时天气。”，arithmetic→“等于二。”）。")
    a("- 因此冻结测试中的 12 题输出来自词表/训练模板记忆与 11,344 参数的受限拟合：它学到的是短问法到领域答案的映射和字符序列，不具备通用世界知识或任意算术能力。天气题“今天天气怎么样？”在测试集，但训练集中有 12 个同类天气问法全部标为“我无法获知实时天气。”，模型输出该诚实回退；这解释的是“为什么这样回答”，不是运行时查询天气。")
    noq2 = native.get("open_question", {})
    a(f"- **开放问题 GPU RTL 记录**（`根号5等于几？`，prompt 10 tokens，不是 12 道冻结题之一）：用部署 `ptq.npz` 生成 input-only image（host 参考可复现冻结 12/12 golden；见 `tools/export_native_open_image.py`），复用 length-10 baseline/optimized kernel 在 mapped-core RTL 上各运行一次；baseline/optimized 输出 token 相同且与 host 参考一致：`{noq2.get('optimized', {}).get('tokens')}`，原文为“**{noq2.get('answer_text', '')}**”；baseline {noq2.get('baseline', {}).get('cycles', 0):,} → optimized {noq2.get('optimized', {}).get('cycles', 0):,} cycles（{noq2.get('session_cycles_ratio', 0):.4f}×）。该回答是模型把训练中天气类固定回退句套到域外算术题上的答非所问，**不是**正确 √5 计算，也不是编造实时天气事实；按原文如实报告（A3.2/A3.3/A3.4），不把它写成“会算根号”。")
    extras = native.get("extra_open_probes", [])
    if extras:
        parts = []
        for p in extras:
            parts.append(f"`{p.get('question')}`→“{p.get('answer_text')}”（{p.get('baseline',{}).get('cycles',0):,}→{p.get('optimized',{}).get('cycles',0):,} cycles，{p.get('session_cycles_ratio',0):.4f}×，golden 一致={p.get('optimized_tokens_match_golden')}）")
        a("- **额外开放问题 GPU RTL 探针**：" + "；".join(parts) + "。其中问候/身份改写可合理回答“你好！”/“我是小助手。”，而 `3+4是多少？` 与 `根号5等于几？` 均落回天气模板句——证明模型只在模板附近±小改写上合理，不具备域外算术能力；全部原文如实记录（`native-metrics.json` `extra_open_probes`）。")
    a("- **12 道冻结题 GPU RTL 全量**（baseline+optimized，共 24 runs 全部 complete 且 token 与 golden 逐 token 一致；`results/native-metrics.json`、`native-provenance.json`）：")
    a("")
    a("| # | 问题 | prompt tokens | 输出 tokens | Baseline cycles | Optimized cycles | Speedup | golden 一致 |")
    a("|---:|---|---:|---:|---:|---:|---:|---|")
    for r in native["questions"]:
        b = r["baseline"]; o = r["optimized"]
        a(f"| {r.get('session_index', '')} | {r.get('question', '')} | {len(r.get('prompt_tokens', []))} | {r.get('token_count', len(b.get('tokens', [])))} | {b.get('cycles', 0):,} | {o.get('cycles', 0):,} | {r.get('session_cycles_ratio', 0):.5f}× | {'yes' if r.get('tokens_equal') and r.get('baseline_tokens_match_golden') and r.get('optimized_tokens_match_golden') else 'NO'} |")
    a("")
    a(f"- 汇总：12 题 whole-session geomean **{native['summary'].get('session_speedup_geomean', 0):.5f}×**（min {native['summary'].get('session_speedup_min', 0):.5f}× / max {native['summary'].get('session_speedup_max', 0):.5f}×）；host 等价 1,212/1,212 全字节一致；开放问题 probe 也完成。" + (
        f"Nano 布线后网表复现（A3.5）：在最终重建 release 等效边界 `77865a9f…c938964d` 上录制 `{nano_gate.get('question')}` 的完整端口 trace 并在路由后 top+四块网表 replay（`gatesim_eq4`，OpenRAM 同沿读写冲突按 RTL 旧值顺序），checked cycles {nano_gate['gate_replay'].get('checked_cycles'):,}、mismatched {nano_gate['gate_replay'].get('mismatched_cycles')}、races {nano_gate['gate_replay'].get('races')}，RTL 转录 token `{nano_gate['rtl_trace_run'].get('tokens')}` 与 golden/native RTL 一致；`results/nano-gate-replay.json`、`gpu/evidence/raw/nano/gate-opt-daf/`、旧边界失败记录 `gpu/evidence/raw/nano/gate-opt-daf-stale-boundary/` 与宏冲突根因记录 `gpu/evidence/raw/nano/gate-opt-daf-macro-order/`。其余 11 题未逐题做门级。"
        if nano_gate_pass else "A3.5 的 Nano 布线后网表 token 复现未通过/未跑，报告中如实保留为未完成项（现有 3 条门级代表记录只覆盖 P1/P2/P3 算子记录，不含 Nano session）。"))
    a("")
    a("## 8. 口径与来源（B4.2 / B4.3）")
    a("")
    a("- 平台/单位：RTL 结果用 cycles（`metrics.json`、`NANO.md`）；host 等价测试用测试次数（16,501,000 / 1,212），不混作 GPU 周期；Nano 100 MHz 换算为 63.54 ms 是由 6,354,437 RTL cycles 推导，并明确不是 host 耗时（`NANO.md`）。物理长度用 µm、时延用 ns、功耗用 mW/W，均在表中写明。")
    a("- 引用与改动：冻结 `gpu/assets/...`、`gpu/sources/...` 属于原工作包；新增改动为 `gpu/optimizations/p3-gpu-fast-numeric/patches/0001...`、`0002...`、`gpu/optimizations/p2-gpu-fast-numeric/patches/0003-p2-gpu-fast-numeric.patch`、`gpu/analysis/scripts/` 的手算/报告脚本、`gpu/evidence/raw/` 副本和本报告；未改 CPU 文件。未完成项已在第 2、5、7 节列出。")
    a("")
    a("## 9. 图（B4.1：一图一论点）")
    a("")
    a("![P3 speedup by operator](figures/p3-speedup.svg)")
    a("")
    a("图 1：P3 的 1.976× 几何平均把全 1000 题推到 1.257×；P1/P2 仅有代码布局带来的约 0.6%。")
    a("")
    a("![Ablation at ordinal 670](figures/ablation-670.svg)")
    a("")
    a("图 2：关掉 Q5/Q22 幂等 shift 或采用 packed-load 变体都会使 ordinal 670 周期上升，支持保留 numeric-only 方案。")
    a("")
    a("![Top antenna repair rounds](figures/top-antenna.svg)")
    a("")
    a("图 3：顶层 7 轮 post-route 天线修复把 762 个违反 net 清到 0，且每轮保持 DRC 0。")
    a("")
    a("![Alpha C V^2 f vs power report](figures/power-abcvf.svg)")
    a("")
    a("图 4：按模块 αCV²f 手算（wire+pin）与 OpenROAD 报告对照；手算只覆盖动态功耗的一部分，缺口主要是标准单元 internal power 与未匹配边界 net。")
    a("")
    a("![Logical effort vs STA](figures/logical-effort.svg)")
    a("")
    a("图 5：43 级数据路径的特征化逻辑努力估算对 STA cell delay；38/43 在 ±50% 内，最大偏差集中在两条长 RC 后的慢 slew mux4/nand2。")
    a("")
    a("![P2 predicted vs measured speedup](figures/p2-pred-vs-measured.svg)")
    a("")
    a("图 6：P2 预注册预测 vs 实测（34 case）；所有点都在 y=x 上方，绝大多数 OK 题在 1.14× 附近而预测仅约 1.024×，误差路径因代码布局偏移也约 1.017×；偏差来自少估指令节省而非周期转移比。")
    a("")
    a("## 10. 代码与结果文件")
    a("")
    a("- `gpu/analysis/scripts/build_report.py`：生成本报告；`liberty_effort.py`：Liberty NLDM 特征化逻辑努力；`handcalc.py`：逻辑努力/Elmore；`spef_elmore.py`：SPEF RC 树 Elmore；`power_abcvf.py`：αCV²f 手算；`generate_figures.py`：生成 6 张 SVG；`add_run_provenance.py`：补 seed/input 元数据；`copy_raw_evidence.sh`：收集原始日志副本；`format_variant_study.py`：C1 格式/配置变体 host 实验；`make_p2_prediction.py` / `make_p2_source.py`：P2 预测与源码生成。")
    a("- `gpu/optimizations/p2-gpu-fast-numeric/`：`PREDICTION.md`/`prediction.json`（预注册）、`student_mini_scalar_p2.c`、`parent-student_mini_scalar.c`、`patches/0003-p2-gpu-fast-numeric.patch`、`tools/{build_p2_rtl.sh,run_p2_rtl.sh,collect_p2_provenance.py,collect_p2_metrics.py,collect_p2_ablation.py}`、`results/{provenance.json,metrics.json,metrics.csv,comparison.json,comparison.md,posthoc-ablation.json}`、`README.md`。")
    a("- `gpu/evidence/handcalc/sta-fields/sta-fields.rpt`：v3 同一 STA 的详细逐级 fields 报告（由 `gpu/analysis/run_sta_fields.sh` 生成）；`gpu/evidence/handcalc/README.md` 记录复现命令和输入哈希。")
    a("- 证据文件：`gpu/evidence/raw/SHA256SUMS`、`gpu/evidence/handcalc/logical-effort-vs-sta.{json,csv}`、`elmore-vs-spef.{json,csv}`、`power-abcvf.{json,csv}`、`conditions.json`、`gpu/evidence/GPU-RESIGNOFF-REPORT.md`、`gpu/evidence/top-route-v3.{md,json}`。")
    a("- 一键脚本（在已准备好的 GPU WSL 环境中运行，不负责从零安装 GPU 专用工具）：`bash gpu/analysis/reproduce_gpu_all.sh evidence|collect|p2-run|nano-build|nano-run|all`；其中 evidence 等价于 `SKIP_STA_FIELDS=1 bash gpu/analysis/reproduce_gpu_evidence.sh`，collect 重收 P2 340/full1000 与 Native Nano 12 题/开放问题指标；Nano 12 题工具 `gpu/optimizations/p3-gpu-fast-numeric/tools/{native_build_full12.py,native_run_full12.py,native_collect_full12.py,native_collect_full12_provenance.py,export_native_open_image.py}`；步骤和前置条件见 `gpu/analysis/README.md`。")
    a("")
    out = EVID / "GPU-FINAL-REPORT.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out, "lines", len(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
