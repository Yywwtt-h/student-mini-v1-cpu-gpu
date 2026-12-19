# Design: CPU P3 exact fast-numeric cut

## 1. 目标与边界

目标不是改变 P3 的数学定义，而是让 CPU 侧 P3 在相同 bit-exact 语义下少做无用功。
所有改动都保持：

- INT8 权重、INT32 累加；
- Q5.11 score / Q10.22 requant 的 RNE ties-to-even；
- 有符号饱和；
- P3 输出 BF16-RNE；
- 生成 token 序列不变。

优化只针对 **CPU（VexRiscv RV32IM + scalar C）**。GPU 和 accelerator 路径不参与
本次 Q&A 计时；accelerator P3 的 RTL 改动已从本分支回退。

## 2. 基线瓶颈

`mini_native_scalar_expert()` 每个 expert 行处理 16 个 intermediate：

```c
for (j = 0; j < 16; ++j) {
    ga = dot(x, gate + j);
    ua = dot(x, up + j);
    course_int32_scale_to_q5_11(ga, input_scale * gate_scale, &g);
    course_int32_scale_to_q5_11(ua, input_scale * up_scale, &u);
    course_q22_requantize_int8((int64_t)course_silu_q11(g) * u, 2^-6, &intermediate[j]);
}
```

两个转换函数都调用：

```c
static uint64_t round_divide_even_u64(uint64_t n, uint64_t d) {
    uint64_t q = n / d;
    uint64_t r = n % d;
    ...
}
```

在 RV32IM 上，64 位 `/` 和 `%` 会展开成 `__udivdi3`/`__umoddi3` 软件例程。每次
Q&A 有 36 次 P3 调用，每次 16 个元素、每个元素 3 次转换，P3 累计 1.79M cycles，
成为 CPU 侧 P3 的最大热点。

## 3. 算法改动

### 3.1 scale 预解码

对每个 expert 只解码一次 scale：

```c
significand = 0x800000 | (scale_bits & 0x7fffff);
q5_shift    = exponent - 139;   // value * sig * 2^(e-127-23) * 2^11
q22_shift   = 128 - exponent;
```

同时校验符号、指数、`[2^-16, 2^16]` 合同范围。

### 3.2 Q5.11：把除法变成移位 + RNE

```c
product = |value| * significand;          // <= 56 bit
if (shift >= 0) rounded = product << shift;
else {
    r = -shift;                           // 1..28
    rounded = product >> r;
    rem = product & ((1ULL << r) - 1);
    half = 1ULL << (r - 1);
    if (rem > half || (rem == half && (rounded & 1))) ++rounded;
}
```

这与 `round_divide_even_u64(product, 1<<r)` 完全等价，因为分母固定是 2 的幂，
RNE 的半值就是 `2^(r-1)`。

### 3.3 Q10.22：预饱和 + 32 位 RV32M 除法

P3 的 observable 结果只有 INT8，所以先判断是否会饱和：

```c
cap = significand * (negative ? 128 : 127);
if (numerator >= cap) return negative ? -128 : 127;
```

如果没有饱和，则：

```text
numerator < 128 * significand <= 128 * 0xFFFFFF < 2^31
```

因此 numerator 和 quotient 都落在 32 位内。此时用 `uint32_t` 的 `/` 和 `%`
（RV32M `divu`/`remu` 硬件指令）即可：

```c
q = n / d;
r = n - q * d;
if (2*r > d || (2*r == d && (q & 1))) ++q;
```

饱和判断和 RNE 的边界与基线 `course_q22_requantize_int8()` 完全一致。

### 3.4 内联 SiLU / BF16，保留简单循环

- `course_silu_q11()` 的 Q5.11→Q5.6 RNE、clamp、2049-entry LUT 查表内联；
- `course_bf16_rne_bits()` 内联；
- 没有采用未保留原始日志的 4 列循环展开历史尝试；可复现的代码膨胀/I-cache 反例是
  `results/ablations-2026-12-17/` 的 `no_q5_fast`（指令更少但 I-bus 4.905 MB、Q&A
  cycles 反超 baseline），详见该目录 README。

## 4. CPU 物理/门级

CPU 网表不变：算法优化在固件/C 层，物理 top 仍是交付的
`physical/cpu/top` + 25 个 ROM bank。

门级部分已经在 WSL 完成零延迟 Verilator 构建：

- SKY130HD 功能单元模型；
- CPU 物理 top + 25 个 ROM bank；
- 缓存宏行为模型；
- Migen `SDRAMPHYModel`；
- 门级 testbench。

但用固定 ROM 启动 10M cycles 没有串口输出，交互固件尚未在门级 netlist 上启动。
因此 A1 的 gate-level 完整 11-token Q&A 尚未完成，需要先解决 ROM/serial-boot
路径。详见 [`physical-cpu/README.md`](physical-cpu/README.md)。

## 5. 为什么 Q&A 会变快

CPU Q&A 的 P3 调用次数固定为 36（1 次 prefill + 10 次 decode，每次 routed+shared
两个 expert）。优化直接减少每次 P3 的指令数和 I-cache 压力：

- P3 cycles：1,792,035 → 972,892（-45.71%）；
- 总 Q&A cycles：11,860,794 → 9,698,379（one-shot，-18.23%）；
- 交互版：9,663,201 cycles（100 MHz 下约 96.63 ms）；
- I-bus bytes：3,691,136 → 1,118,752（-69.69%）。

P1/P2 代码未改；P2 也因代码布局/缓存效应略有下降，P1 有 ~3.8% 上升，但总时间仍
显著下降。报告保留这个非均匀变化，没有只挑有利指标。

## 6. 正确性论证

1. Q5.11 的右移分母为 2 的幂，shift+RNE 与 `round_divide_even_u64` 逐位等价；
2. Q10.22 的预饱和阈值与基线的 `rounded > 127` / `rounded >= 128` 边界一致；
3. 未饱和时 numerator < 2^31，32 位除法不截断；
4. RNE 的 tie 判断使用 `2*remainder` 与分母比较，和基线一致；
5. 输出仍走 `course_bf16_rne_bits` 的同一 RNE 规则；
6. 12/12 host preflight 的 token、hidden、logits 位级一致；
7. CPU RTL Q&A 的 11 个 token 完全一致；
8. 交互 chat 回放 12/12 冻结问题 token 完全一致。

## 7. 可复现命令

见 [`README.md`](README.md)、[`interactive/README.md`](interactive/README.md) 和
[`physical-cpu/README.md`](physical-cpu/README.md)。所有中间构建产物只写到 WSL
的 `/home/ywt/cpu-resignoff/mini/`，本目录只保存源码补丁、验证脚本、日志和指标。
