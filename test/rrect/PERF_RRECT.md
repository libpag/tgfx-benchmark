# RRect 绘制性能测试报告

## 1 背景

测量普通 Rect、专用 RRect 绘制和通用 DrawPath 绘制的性能。Rect 作为无圆角基础参考。baseline 不包含平滑度和 SmoothRRectsVertexProvider，因此平滑用例只在 candidate 上测量；其余四类用例使用相同输入做双分支对照，不用 Rect 的 FPS 差值推算单次 RRect 成本。

测试数据只适用于本报告的微基准场景，不代表正式应用的整帧性能。

## 2 测试方案

| 用例 | 目标绘制路径 | 测试配置 |
|---|---|---|
| ParticleBench-Rect | AARectsVertexProvider（基础参考） | baseline、candidate |
| ParticleBench-AAComplexRRect | AAComplexRRectsVertexProvider | baseline、candidate |
| ParticleBench-SmoothRRect | SmoothRRectsVertexProvider | candidate |
| ParticleBench-RRect | AARRectsVertexProvider | baseline、candidate |
| ParticleBench-PathRRect | DrawPath（普通 RRect 自动回退） | baseline、candidate |
| ParticleBench-SmoothPathRRect | DrawPath（平滑 RRect 自动回退） | candidate |

所有用例均为填充、抗锯齿绘制。粒子尺寸为 4～14 乘以 density，随机种子和运动参数一致；普通单半径用例的半径为宽度的 25%，复杂用例四角半径按宽高分别取 (15%,20%)、(25%,15%)、(20%,30%)、(30%,20%)，平滑用例的 smoothness 为 0.6。DrawPath 用例仍调用 Canvas::drawRRect()。一个角的 X/Y 半径分别为宽度的 1% 和高度的 25%，其余三角半径为宽度的 25%。普通 RRect 通过小半径回退，平滑 RRect 通过长短轴比回退；baseline 在 Canvas 层回退，candidate 在 RenderContext 层选择 RRectDrawType::Path。
每个用例每配置运行 5 轮。每轮最多等待 120 秒达到稳定，稳定后采样 10 秒，fps 取窗口内 PERF 采样的平均值，drawCount 取窗口内最后一个值；轮间冷却 8 秒。可按配置和用例分段运行，最终从同一批日志重建报告。测试使用 Release 构建和独立构建目录，原始日志在报告生成后删除。

## 3 结果汇总

下表仅列有效轮的平均值；变化为 candidate 减 baseline，格式为绝对值（百分率）。

### 3.1 双分支对照用例

| 用例 | baseline fps | candidate fps | fps 变化 | baseline count | candidate count | count 变化 |
|---|---:|---:|---:|---:|---:|---:|
| ParticleBench-Rect | 59.62 | 57.05 | -2.57 (-4.31%) | 635761 | 656039 | +20278.40 (+3.19%) |
| ParticleBench-AAComplexRRect | 59.58 | 59.81 | +0.22 (+0.37%) | 244392 | 229560 | -14832.80 (-6.07%) |
| ParticleBench-RRect | 59.75 | 59.65 | -0.10 (-0.18%) | 275513 | 262380 | -13133.20 (-4.77%) |
| ParticleBench-PathRRect | 51.57 | 52.85 | +1.28 (+2.48%) | 2188 | 2113 | -74.20 (-3.39%) |

### 3.2 candidate 新增用例

| 用例 | candidate fps | candidate count |
|---|---:|---:|
| ParticleBench-SmoothRRect | 57.08 | 240572 |
| ParticleBench-SmoothPathRRect | 52.94 | 2025 |

## 4 详细数据

### 4.1 baseline

TGFX_DIR=../TGFX_WT_2，提交 a68e0f5de，构建目录 cmake-build-bench-rrect-baseline。

#### ParticleBench-Rect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.99 | 369278 |
| Run2 | 有效 | 59.92 | 693068 |
| Run3 | 有效 | 59.39 | 709803 |
| Run4 | 有效 | 59.45 | 704694 |
| Run5 | 有效 | 59.34 | 701961 |
| 平均 | - | 59.62 | 635761 |
| 最小 | - | 59.34 | 369278 |
| 最大 | - | 59.99 | 709803 |

#### ParticleBench-AAComplexRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.90 | 164426 |
| Run2 | 有效 | 59.68 | 262576 |
| Run3 | 有效 | 58.83 | 264597 |
| Run4 | 有效 | 59.79 | 264823 |
| Run5 | 有效 | 59.73 | 265540 |
| 平均 | - | 59.58 | 244392 |
| 最小 | - | 58.83 | 164426 |
| 最大 | - | 59.90 | 265540 |

#### ParticleBench-RRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.77 | 295750 |
| Run2 | 有效 | 59.53 | 295233 |
| Run3 | 有效 | 59.79 | 209409 |
| Run4 | 有效 | 59.75 | 291056 |
| Run5 | 有效 | 59.91 | 286116 |
| 平均 | - | 59.75 | 275513 |
| 最小 | - | 59.53 | 209409 |
| 最大 | - | 59.91 | 295750 |

#### ParticleBench-PathRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 45.15 | 2327 |
| Run2 | 有效 | 54.65 | 2089 |
| Run3 | 有效 | 47.76 | 2388 |
| Run4 | 有效 | 55.16 | 2076 |
| Run5 | 有效 | 55.12 | 2058 |
| 平均 | - | 51.57 | 2188 |
| 最小 | - | 45.15 | 2058 |
| 最大 | - | 55.16 | 2388 |

### 4.2 candidate

TGFX_DIR=../TGFX_WT_0，提交 6f6984ba6，构建目录 cmake-build-bench-rrect-candidate。

#### ParticleBench-Rect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.33 | 699274 |
| Run2 | 有效 | 59.81 | 614671 |
| Run3 | 有效 | 47.35 | 564024 |
| Run4 | 有效 | 59.68 | 707580 |
| Run5 | 有效 | 59.08 | 694647 |
| 平均 | - | 57.05 | 656039 |
| 最小 | - | 47.35 | 564024 |
| 最大 | - | 59.81 | 707580 |

#### ParticleBench-AAComplexRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.64 | 250201 |
| Run2 | 有效 | 59.58 | 213198 |
| Run3 | 有效 | 59.87 | 260247 |
| Run4 | 有效 | 60.02 | 162915 |
| Run5 | 有效 | 59.92 | 261237 |
| 平均 | - | 59.81 | 229560 |
| 最小 | - | 59.58 | 162915 |
| 最大 | - | 60.02 | 261237 |

#### ParticleBench-SmoothRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.90 | 154584 |
| Run2 | 有效 | 59.17 | 226630 |
| Run3 | 有效 | 58.15 | 260434 |
| Run4 | 有效 | 53.96 | 280719 |
| Run5 | 有效 | 54.23 | 280495 |
| 平均 | - | 57.08 | 240572 |
| 最小 | - | 53.96 | 154584 |
| 最大 | - | 59.90 | 280719 |

#### ParticleBench-RRect

该用例按相同计时与采样口径单独重测 5 轮，其他用例沿用首轮数据。

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 59.53 | 292147 |
| Run2 | 有效 | 59.50 | 292804 |
| Run3 | 有效 | 59.39 | 294698 |
| Run4 | 有效 | 60.09 | 140398 |
| Run5 | 有效 | 59.72 | 291851 |
| 平均 | - | 59.65 | 262380 |
| 最小 | - | 59.39 | 140398 |
| 最大 | - | 60.09 | 294698 |

#### ParticleBench-PathRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 49.51 | 2070 |
| Run2 | 有效 | 55.93 | 2036 |
| Run3 | 有效 | 49.44 | 2289 |
| Run4 | 有效 | 55.82 | 2052 |
| Run5 | 有效 | 53.54 | 2120 |
| 平均 | - | 52.85 | 2113 |
| 最小 | - | 49.44 | 2036 |
| 最大 | - | 55.93 | 2289 |

#### ParticleBench-SmoothPathRRect

| 轮次 | 状态 | fps | drawCount |
|---|---|---:|---:|
| Run1 | 有效 | 48.03 | 2015 |
| Run2 | 有效 | 54.00 | 2052 |
| Run3 | 有效 | 49.94 | 2124 |
| Run4 | 有效 | 56.62 | 1930 |
| Run5 | 有效 | 56.12 | 2004 |
| 平均 | - | 52.94 | 2025 |
| 最小 | - | 48.03 | 1930 |
| 最大 | - | 56.62 | 2124 |
