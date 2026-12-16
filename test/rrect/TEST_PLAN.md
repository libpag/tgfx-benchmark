# RRect 绘制性能测试方案

## 1 测试目的

测量普通 Rect 与五类 RRect 绘制路径的性能。baseline 不支持平滑度，只测 Rect 和三种普通 RRect 用例；candidate 增加两种平滑 RRect 用例。四种共有用例做双分支对照，新增用例只呈现 candidate 数据。Rect 仅作无圆角基础参考，不用其 FPS 差值推算单次 RRect 的额外成本。

## 2 测试配置

| 配置 | TGFX 路径 | 提交 | 独立 Release 构建目录 |
|---|---|---|---|
| baseline | ../TGFX_WT_2 | a68e0f5de | cmake-build-bench-rrect-baseline |
| candidate | ../TGFX_WT_0 | 6f6984ba6 | cmake-build-bench-rrect-candidate |

## 3 用例与参数

| 用例 | 目标绘制路径 | 配置 | 圆角参数 |
|---|---|---|---|
| ParticleBench-Rect | AARectsVertexProvider | baseline、candidate | 无圆角 |
| ParticleBench-AAComplexRRect | AAComplexRRectsVertexProvider | baseline、candidate | 四角半径按宽高分别取 (15%,20%)、(25%,15%)、(20%,30%)、(30%,20%) |
| ParticleBench-RRect | AARRectsVertexProvider | baseline、candidate | 四角半径均为宽度的 25% |
| ParticleBench-SmoothRRect | SmoothRRectsVertexProvider | candidate | 半径为宽度的 25%，smoothness=0.6 |
| ParticleBench-PathRRect | DrawPath（自动回退） | baseline、candidate | 普通 RRect，一个角半径为宽度的 1%、高度的 25%，其余三角半径为宽度的 25% |
| ParticleBench-SmoothPathRRect | DrawPath（自动回退） | candidate | 平滑 RRect，一个角半径为宽度的 1%、高度的 25%，其余三角半径为宽度的 25%，smoothness=0.6 |

- 所有用例使用填充和抗锯齿，粒子尺寸为 4～14 乘以 density，随机种子与运动参数一致。
- 绘制数量从 1 开始，每轮最多增至 1000000，目标为 60 fps。
- DrawPath 用例仍调用 Canvas::drawRRect()，不直接调用 Canvas::drawPath()。一个角的 X/Y 半径分别为宽度的 1% 和高度的 25%，其余三角半径为宽度的 25%。普通 RRect 因 X 半径低于 0.5 设备像素回退；平滑 RRect 因该角长短轴比为 25、超过平滑距离求解支持的 4 倍上限而回退。baseline 在 Canvas 层回退，candidate 在 RenderContext 层选择 RRectDrawType::Path；平滑用例额外设置 smoothness=0.6。
- 正式跑分前使用一次性 [Probe] 日志核验实际分发路径；核验后还原探针并重新构建，再开始正式测量。

## 4 采样与输出

- 每个适用配置、每个用例运行 5 轮；每轮最多等待 120 秒达到稳定，稳定后采样 10 秒，轮间冷却 8 秒。可按配置和用例分段运行，全部完成后从同一批日志重建报告。
- fps 取采样窗口内 PERF 行的平均值，drawCount 取窗口内最后一个值；连续 3 轮失败则停止并排查，不生成结果报告。
- 报告写入 test/rrect/PERF_RRECT.md：Rect 作为基础参考与其他共有用例一样列 baseline、candidate 及变化，新增用例只列 candidate；详细数据包含逐轮结果及平均值、最小值和最大值。
- 报告核对完成后删除原始日志和 Python 缓存，报告为唯一留档。
