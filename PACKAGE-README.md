# 整合包说明 · student-mini-v1 CPU + GPU（2026-12-21）

本目录是把 `student-mini-v1-cpu-gpu` 工作区在 **2026-12-21 的最新状态** 整合成的一个自包含交付包，
并在保持原始文件不变的前提下增加全包校验清单、统一证据链索引与按
`清单-个人-设计与分析.md` 完成的逐项评分报告。

## 1. 版本与来源

- 源仓库：`https://github.com/Yywwtt-h/student-mini-v1-cpu-gpu.git`
- 分支：`p3-fast-numeric`
- HEAD：`78185780d1b92a5290bb1813b3ff32b20750372f`（2026-12-21 19:44:29 +0800）
- 复制时工作区干净；`.git/` 完整保留，可核对父版本与提交历史。
- 复制时只排除了 `__pycache__/`、`*.pyc` 缓存，不涉及任何报告、日志、JSON、网表、物理或功耗证据。

## 2. 包内容

| 路径 | 角色 |
|---|---|
| `release/` | 冻结基线发布包（`MANIFEST.sha256`、`evidence-index.json`、基线数据/物理/功耗/源码），只读口径 |
| `cpu/` | CPU 工作区：`assets/`（含被 `.gitignore` 忽略的物理/功耗镜像）、`sources/`、`optimizations/`、`submission/`（报告与审计结果） |
| `gpu/` | GPU 工作区：`assets/`、`sources/`、`evidence/`（含 `GPU-FINAL-REPORT.md` 与 `raw/` 原始日志）、`optimizations/`、`analysis/` |
| `shared/` | 共享工具链与跨芯片停机脚本 |
| `GIT-VERSION.txt` | 打包版本信息 |
| `PACKAGE-README.md` | 本文件 |
| `SCORING-REPORT.md` | 按个人清单的完整评分报告（48 个检查点、A2 计算、差异、待补项、答辩问题） |
| `UNIFIED-EVIDENCE-INDEX.md` | 统一证据链索引（检查点 → 证据文件 → 校验结果） |
| `EVIDENCE-DISCREPANCIES.md` | 跨文件数字/口径不一致与过期表述的核对记录 |
| `PACKAGE-MANIFEST.sha256` | 包内全部文件（除清单自身）的 SHA-256 清单 |
| `verify_package.py` | 独立校验脚本：清单哈希 + 关键锚点 + 结果 JSON + 原始日志哈希 |
| `PACKAGE-VERIFICATION.json` | 校验脚本的实际输出 |

## 3. 证据链完整性核对（已在源工作区与包内执行）

1. **冻结发布包**：`python3 release/verify_release.py` 输出
   `"problems": [], "problem_count": 0`，`files=2572`、`aliases=1145`、`records CPU 1000 PASS / GPU 1000 PASS`。
2. **CPU 提交自检**：`python3 cpu/submission/scripts/verify_submission.py` 输出 `all_pass=true`，
   含最终 A2 物理签核 `WORST_SETUP=0.029031888825815883 ns`、`WORST_HOLD=0.11872125840674776 ns`、
   `TNS 0`、`DRC 0`、`antenna 0`，RTL/最终 A2 网表双臂 1000/1000 golden 且逐题计数器一致。
3. **CPU 资产审计**：`python3 cpu/submission/scripts/audit_cpu_evidence.py` 重新生成
   `cpu/submission/results/evidence_audit.json`（基线 1000 PASS；类别 360/360/180/100；Nano 12/12）。
4. **GPU 原始日志**：`gpu/evidence/raw/SHA256SUMS` 逐文件校验通过（123 个文件，全部 OK）。
5. **GPU 全量矩阵**：`gate-matrix.json` / `gate-matrix-{optimized,baseline}.json` 与
   `gpu/evidence/raw/gate-matrix/*.ordinals.jsonl.gz` 各 1000 条、全部 complete、0 mismatch、0 race。
6. **全包清单**：`PACKAGE-MANIFEST.sha256` 覆盖包内所有文件；`verify_package.py` 复核全部哈希与
   关键结果 JSON 的数值锚点，输出保存为 `PACKAGE-VERIFICATION.json`。

复核命令（在包根目录执行）：

```bash
python3 verify_package.py
# 可选：额外复跑冻结发布包校验（约 2 分钟）
python3 release/verify_release.py
```

## 4. 当前最新结论（与本包一致）

- **冻结发布包**：完整性通过，`release.json` 仍如实保留状态 `PARTIAL_NOT_RELEASED`，唯一未过发布门为
  `one-hour`（未达成），未改写。
- **CPU 优化与物理**：最终 A2 平坦物理实现已签核（setup WNS +0.0290318888 ns、hold WNS +0.1187212584 ns、
  TNS 0、DRC 0、antenna 0）。CPU 1000 题四处矩阵齐全：基线 RTL、优化后 RTL、最终 A2 布线后网表基线臂/优化臂，
  均 1000/1000 golden；逐题周期几何平均 **1.34205×**（P1 1.18770×、P2 1.42127×、P3 1.42945×），
  门级逐题 cycles/instructions/ibus/dbus 与 RTL 完全相同。NanoChat 整次会话 **-18.23%（one-shot）/ -19.88%（交互）**。
- **GPU 优化**：最终 P3+P2 设备端源全 1000 条 RTL 逐位通过，几何平均 **1.31368×**；同一最终源在布线后
  top+四块网表上的 1000+1000 门级矩阵全部完成（301,736,145 checked cycles，0 mismatch，0 race），
  门级周期几何平均 **1.30768×**。NanoChat 12 题整次会话几何平均 **1.30458×**，问题 `嗨` 的 token 已在
  最终重建边界布线后网表零失配复现。P2 预注册预测 1.01812× 对实测 1.10855×，偏差已定位并解释。
- **仍开放/未宣称通过**：CPU 完整 11-token Icarus SDF 时序长跑（已到 READY、正确回显并推进到 5.2M cycles 后
  于 2026-12-21 暂停保存）；最终 A2 新网表活动功耗回放；GDS 合并（宿主缺 KLayout/ROM-bank GDS）；
  干净机器端到端一键安装（当前一键入口已在准备好的 WSL 主机验证 CPU 侧，GPU 专用资产仍需按文档准备）；
  GPU-only 10000 µm v3 重签核仍为 HOLD（与软件优化分开，不作为本包 D.2 的硬件签核）。

## 5. 使用提醒

- `SCORING-REPORT.md` 中的评分只依据包内可打开、可核对的文件与原始数字，不给“全部通过”的文字说明加分。
- 包内存在两份原始报告：`cpu/submission/report/REPORT.md`（CPU）与 `gpu/evidence/GPU-FINAL-REPORT.md`（GPU）。
  评分时把两者合起来视为本整合包的报告材料；原报告未被改写。
- 已知的跨文件不一致/过期表述集中在 `EVIDENCE-DISCREPANCIES.md`，主要是：CPU 报告一处把 4 KiB I-cache
  写成 16 KiB；GPU 汇总报告对 trace 矩阵“0 差异 / 1.31354×”的表述与 `full1000` 的 1.31368× 及 90 条协议题
  周期差 18,138 不一致；GPU 汇总报告仍写“CPU 布线后网表全量 1000 题矩阵未完成”，已被 2026-12-20 的
  CPU 提交 `ec605bf` 与 `cpu-1000-gate` 证据取代。上述问题不影响 2000 题逐位正确性与提速等级，但应留意。
