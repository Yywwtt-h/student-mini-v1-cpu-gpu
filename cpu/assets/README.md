# CPU assets

这些是 `release/` 中 CPU 侧资产的**工作副本**，用于 CPU 独立迭代；`release/` 仍是发布校验的规范副本。

| 目录 | 来源 | 说明 |
|---|---|---|
| `physical/` | `release/physical/cpu/` | top + 25 个 ROM bank；逐文件 SHA 与 release 一致 |
| `power/` | `release/power/cpu/` | 逐 seed 功耗；逐文件 SHA 与 release 一致 |
| `data/` | `release/data/` 的 CPU 切片 | 记录/数组/golden/摘要/资源/Nano；`summary/*.csv` 与 `physical.json` 已按 cpu 过滤 |

这些副本默认不纳入 git（见根 `.gitignore`），避免与 `release/` 重复存储。需要刷新时从 `release/` 重新复制；需要保留新结果时写 `cpu/work/` 或新的证据目录。

核对示例：

```bash
cd cpu
python3 - <<'PY'
import hashlib, pathlib
for rel in ('assets/physical/top/6_final.v.gz', 'assets/power/p1-seed01/power.json'):
    p = pathlib.Path(rel)
    print(rel, hashlib.sha256(p.read_bytes()).hexdigest()[:16])
PY
```
