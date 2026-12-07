# Design: CPU P3 exact fast-numeric cut

## 1. 目标与边界

目标不是改变 P3 的数学定义，而是让 CPU 侧 P3 在相同 bit-exact 语义下少做无用功。
所有改动都保持：

- INT8 权重、INT32 累加；
- Q5.11 score / Q10.22 requant 的 RNE ties-to-even；
- 有符号饱和；
- P3 输出 BF16-RNE；
- 生成 token 序列不变。

优化只针对 **CPU（VexRiscv RV32IM + scalar C）**。GPU 和 accelerator 路径未参与本次
Q&A 计时。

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
- 没有做 4 列循环展开。实验数据：4 列展开把 P3 降到 819,591 cycles，但代码体积
  膨胀使 I-bus bytes 从 2.3M 升到 4.5M，Q&A 总 cycles 反而从 10.48M 升到 11.75M，
  因此回退到简单循环。

## 4. 电路改动（P3 数值 RTL）

`int32_scale_to_q5_11.sv`：

- 基线使用 96 位 `extended/quotient/remainder/half`，再右移得到商并做 RNE；
- 优化后只用 56 位 `product`，右移/掩码/半值比较均在 64 位内完成；
- 保留 `fp32_scale_check` 合同检查。

`q22_requantize_int8.sv`：

- 基线直接写 `numerator / significand_wide` 和 `%`，Yosys 中对应一个 81 位
  `$div` 和一个 `$mod`；
- 优化后先比较 `positive_cap/negative_cap`，未饱和时用 8+16 组 24×8 比较/乘法
  leg 做 radix-16 digit search；
- 结构上不再有 `$div`/`$mod`，且所有中间乘积都在 32 位内。

Yosys `proc; opt; stat` 结构对比：

- 旧 `q22_requantize_int8`：`$div` 1 个、`$mod` 1 个；
- 新 `q22_requantize_int8`：`$div/$mod` 0 个，`$mul` 21 个、`$ge` 26 个；
- 旧 `int32_scale_to_q5_11`：wire bits 1396；
- 新 `int32_scale_to_q5_11`：wire bits 1076。

RTL 单元验证使用 Verilator 组合测试台，向量由 `rtl_oracle` 生成：

```text
Q5  cases=20009 mismatches=0
Q22 cases=20011 mismatches=0
```

## 5. 为什么 Q&A 会变快

CPU Q&A 的 P3 调用次数固定为 36（1 次 prefill + 10 次 decode，每次 routed+shared
两个 expert）。优化直接减少每次 P3 的指令数和 I-cache 压力：

- P3 cycles：1,792,035 → 972,892（-45.71%）；
- 总 Q&A cycles：11,860,794 → 9,698,379（-18.23%）；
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
7. CPU RTL Q&A 的 11 个 token 完全一致。

## 7. 可复现命令

见 [`README.md`](README.md) 与 `tools/`。所有中间构建产物只写到 WSL 的
`/home/ywt/mini/sources/build/`，本目录只保存源码补丁、验证脚本、日志和指标。
