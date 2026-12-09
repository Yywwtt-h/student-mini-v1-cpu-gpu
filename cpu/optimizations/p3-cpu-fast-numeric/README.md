# P3 CPU fast-numeric cut

本目录记录一次针对 **CPU 侧 P3** 的单刀优化：把 P3 每个 expert 行里反复执行的
Q5.11/Q10.22 定点转换，从“每次调用都做 64 位软件除法”改成“每个 expert 只解码一次
scale，并按精确的移位/预饱和/32 位 RV32M 除法完成”。

加速器 P3（B12/B13）不在本任务范围；相关 RTL 改动已从本分支回退。这里只保留
CPU 固件/C 快速路径、交互运行时和 CPU 物理/门级验证。

## 结果（同一 CPU RTL、同一镜像、同一问题）

问题：`根号5=？`

- prompt tokens：`[1, 2, 5, 5, 5, 5, 111, 3]`
- 生成 tokens：`[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`
- 文本：**我无法获知实时天气。**

| 指标 | baseline | optimized | 变化 |
|---|---:|---:|---:|
| CPU Q&A cycles（one-shot） | 11,860,794 | 9,698,379 | **-18.23%** |
| CPU Q&A cycles（interactive） | — | 9,663,201 | 100 MHz 下约 **96.63 ms** |
| P3 cycles（36 次调用） | 1,792,035 | 972,892 | **-45.71%** |
| instructions | 6,810,188 | 6,472,185 | -4.96% |
| I-bus bytes | 3,691,136 | 1,118,752 | **-69.69%** |
| D-bus bytes | 1,783,852 | 1,642,764 | -7.91% |

生成 token 序列完全不变；这是数值语义等价的性能优化，不是改答案。

## 这一刀

基线里 P3 的每个 intermediate 元素都要调用：

- `course_int32_scale_to_q5_11()`：内部用 `round_divide_even_u64()` 做 64 位除法；
- `course_q22_requantize_int8()`：内部同样用 64 位除法；
- 每个 expert 行 16 个元素，每次 Q&A 36 次 P3 调用。

在 RV32IM 上，64 位除法不是一条指令，而是 `__udivdi3`/`__umoddi3` 软件展开。
优化后：

1. 每个 expert 只解码一次 `input_scale * weight_scale` 的 exponent/significand；
2. Q5.11 的右移分母是 2 的幂，直接用 shift + RNE 余数判断，不再除法；
3. Q10.22 先和饱和阈值比较；未饱和时 `numerator < 128 * significand < 2^31`，
   用 RV32M 的 32 位 `divu` 一条硬件除法完成；
4. SiLU LUT 查表和 BF16-RNE 内联，减少函数调用；
5. 保留原来的 16 元素简单循环，不做 4 列展开——实验显示 4 列展开虽然把 P3 降到
   0.82M cycles，但代码膨胀导致 I-cache 抖动，Q&A 总时间反而升到 11.75M cycles，
   因此丢弃。

## 交互版

运行时 prompt + UART chat 已在同一 CPU RTL 上跑通：

- `STUDENT_CHAT_READY` / `student-mini>`；
- 运行时 UTF-8 问题 → 镜像 tokenizer → `[BOS, USER, ..., ASSISTANT]`；
- 流式输出、EOS、12-token 截断；
- `quit`/`exit` 退出；
- 12/12 冻结 CPU 问题 token 完全一致；
- 交互运行 `根号5=？` 为 9,663,201 cycles。

详见 [`interactive/README.md`](interactive/README.md)。

## 验证

- **24/24** 冻结 CPU/GPU 会话在 host PTQ 参考上逐 token 一致；
- **12/12** 冻结测试问题在 host C preflight 上 token/hidden/logits 位级一致；
- **12/12** 交互 chat 回放 token 与冻结 CPU 会话一致；
- CPU RTL Q&A 的 token 序列与 baseline 完全一致。

证据：

- [`results/metrics.json`](results/metrics.json)、[`results/metrics.csv`](results/metrics.csv)
- [`results/baseline-cpu-rtl.txt`](results/baseline-cpu-rtl.txt)
- [`results/optimized-cpu-rtl.txt`](results/optimized-cpu-rtl.txt)
- [`results/host-preflight-12of12.json`](results/host-preflight-12of12.json)
- [`interactive/results/`](interactive/results/)

## CPU 物理 / 门级状态

门级 netlist 已在 WSL 中完成 **零延迟 Verilator 构建**：

- SKY130HD 功能单元模型；
- CPU 物理 top + 25 个 ROM bank；
- 缓存宏行为模型；
- Migen `SDRAMPHYModel`；
- 门级 testbench。

但用固定 ROM 启动 10M cycles 没有串口输出，交互固件尚未在门级 netlist 上启动。
因此 **A1 的 gate-level 完整 11-token Q&A 尚未完成**，需要先解决 ROM/serial-boot
路径。详见 [`physical-cpu/README.md`](physical-cpu/README.md)。

## 复现

CPU RTL 构建：

```bash
cd sources
python scripts/run_cpu_local.py --image-dir <image-dir>
```

交互构建与回放：

```bash
python interactive/tools/build_chat_sim.py --image-dir <image-dir> --work /tmp/p3-chat-sim
python interactive/tools/chat_driver.py --sim /tmp/p3-chat-sim/soc/gateware/obj_dir/Vsim --question '根号5=？'
python interactive/tools/chat_regression.py --sim /tmp/p3-chat-sim/soc/gateware/obj_dir/Vsim
```

host C preflight：

```bash
python tools/p3_fast_preflight.py
```

## 目录与维护

```text
optimizations/
  README.md
  p3-cpu-fast-numeric/
    README.md
    design.md
    patches/
      0001-p3-cpu-fast-numeric.patch
    results/
      metrics.json / metrics.csv
      baseline-cpu-rtl.txt
      optimized-cpu-rtl.txt
      host-preflight-12of12.json
    interactive/
      README.md
      tools/
      results/
    physical-cpu/
      README.md
      rtl/
      models/
      tools/
      results/
    tools/
      p3_fast_preflight.py
```

工作区约定：

- `main` 保持原始发布包不变；
- 优化提交在分支 `p3-fast-numeric`；
- 构建产物只留在 WSL 的 `/home/ywt/cpu-resignoff/mini/`，不进入工作区；
- 工作区只提交源码改动、补丁、测量结果和文档。
