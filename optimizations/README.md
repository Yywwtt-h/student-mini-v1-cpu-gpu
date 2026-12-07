# Optimizations

本目录保存工作区内的优化实验，按“一次一刀”分目录维护。每个目录包含：

- 目标、边界与结论（`README.md`）
- 设计推导与取舍（`design.md`）
- 可复现脚本（`tools/`）
- 源码补丁（`patches/`）
- 原始测量日志与指标（`results/`）

## 目录

| 目录 | 平台/算子 | 状态 | 结果 |
|---|---|---|---|
| [`p3-cpu-fast-numeric`](p3-cpu-fast-numeric/README.md) | CPU / P3 | 已完成 | P3 cycles -45.71%，Q&A cycles -18.23%，token 完全一致 |

## 约定

- `main` 保持原始发布包；优化在独立分支上提交。
- 构建产物不进入工作区，只保留补丁、脚本、日志和指标。
- 每个结果都绑定同一输入镜像、prompt tokens 和生成 tokens。
