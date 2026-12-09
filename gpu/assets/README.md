# GPU assets

这些是 `release/` 中 GPU 侧资产的**工作副本**，用于 GPU 独立重签核；`release/` 仍是发布校验的规范副本。

| 目录 | 来源 | 说明 |
|---|---|---|
| `physical/` | `release/physical/gpu/` | top + q0..q3 + fullchip-sta + partition；逐文件 SHA 与 release 一致 |
| `power/` | `release/power/gpu/` | 逐 seed 功耗 + 每 seed 的 q0..q3 分块功耗；逐文件 SHA 与 release 一致 |
| `data/` | `release/data/` 的 GPU 切片 | 记录/数组/golden/摘要/资源/Nano；`summary/*.csv` 与 `physical.json` 已按 gpu 过滤 |

`gpu/evidence/backup-progress/` 是另一次 GPU-only 重签核的恢复快照，不是发布资产，也不是新的 PASS 证据。

这些副本默认不纳入 git（见根 `.gitignore`），避免与 `release/` 重复存储。需要刷新时从 `release/` 重新复制；9000 新结果写到 `/home/ywt/gpu-resignoff/sources/build/`，再汇总到 `gpu/work/` 或 `gpu/evidence/`。
