# P3 CPU fast-numeric cut

本目录记录一次针对 **CPU 侧 P3** 的单刀优化：把 P3 每个 expert 行里反复执行的
Q5.11/Q10.22 定点转换，从“每次调用都做 64 位软件除法”改成“每个 expert 只解码一次
scale，并按精确的移位/预饱和/32 位 RV32M 除法完成”。算法侧改动直接进入 CPU 的
`mini_native_scalar_expert`，电路侧对应简化 P3 数值 RTL 的宽除法器。

## 结果（同一 CPU RTL、同一镜像、同一问题）

问题：`根号5=？`

- prompt tokens：`[1, 2, 5, 5, 5, 5, 111, 3]`
- 生成 tokens：`[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]`
- 文本：**我无法获知实时天气。**

| 指标 | baseline | optimized | 变化 |
|---|---:|---:|---:|
| CPU Q&A cycles | 11,860,794 | 9,698,379 | **-18.23%** |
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

电路侧同步把 P3 数值 RTL 的宽组合逻辑缩小：

- `int32_scale_to_q5_11.sv`：去掉 96 位 quotient/remainder 网络，改为 56 位 product
  + 64 位 shift/RNE；
- `q22_requantize_int8.sv`：去掉 81 位 `/` 和 `%`，改为预饱和判断 + radix-16
  digit search；结构上不再有 `$div`/`$mod`。

详细推导见 [`design.md`](design.md)。

## 验证

- **24/24** 冻结 CPU/GPU 会话在 host PTQ 参考上逐 token 一致；
- **12/12** 冻结测试问题在 host C preflight 上 token/hidden/logits 位级一致；
- **Q5: 20,009/20,009，Q22: 20,011/20,011** 随机/边界向量在 Verilator 上
  与 `rtl_oracle` 位级一致；
- CPU RTL Q&A 的 token 序列与 baseline 完全一致。

证据文件：

- [`results/metrics.json`](results/metrics.json)、[`results/metrics.csv`](results/metrics.csv)
- [`results/baseline-cpu-rtl.txt`](results/baseline-cpu-rtl.txt)
- [`results/optimized-cpu-rtl.txt`](results/optimized-cpu-rtl.txt)
- [`results/host-preflight-12of12.json`](results/host-preflight-12of12.json)
- [`results/rtl-fast-numeric-test.txt`](results/rtl-fast-numeric-test.txt)

## 复现

CPU RTL 环境（WSL/LiteX/VexRiscv/Verilator）的构建步骤与本次一致：

```bash
cd sources
python scripts/run_cpu_local.py --image-dir <image-dir>
```

其中 `<image-dir>` 是包含 `image.bin`、`manifest.json`、
`student_mini_native_image.h` 的 P3 CPU 镜像目录。控制台里的
`STUDENT_NATIVE_OPERATOR op=3` 即 P3 累计 cycles。

host C 与 RTL 数值单元验证：

```bash
python tools/p3_fast_preflight.py
python tools/make_fast_numeric_vectors.py
bash tools/run_rtl_fast_numeric.sh
```

## 目录与维护

```text
optimizations/
  README.md                         # 索引
  p3-cpu-fast-numeric/
    README.md                       # 本文件
    design.md                       # 算法/电路推导与取舍
    patches/
      0001-p3-cpu-fast-numeric.patch
    results/
      metrics.json / metrics.csv
      baseline-cpu-rtl.txt
      optimized-cpu-rtl.txt
      host-preflight-12of12.json
      rtl-fast-numeric-test.txt
    tools/
      p3_fast_preflight.py
      make_fast_numeric_vectors.py
      fast_numeric_tb.sv
      fast_numeric_tb.cpp
      run_rtl_fast_numeric.sh
```

工作区约定：

- `main` 保持原始发布包不变；
- 优化提交在分支 `p3-fast-numeric`；
- 构建产物只留在 WSL 的 `/home/ywt/mini/sources/build/`，不进入工作区；
- 工作区只提交源码改动、补丁、测量结果和文档。
