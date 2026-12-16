#!/usr/bin/env python3
"""RRect rendering benchmark for the baseline and smooth-corner branches.

Run one segment:
  BENCH_CONFIG=rrect-baseline BENCH_CASE=ParticleBench-Rect python3 test/rrect/bench_rrect.py

After all segments, rebuild the report from their logs:
  python3 .codebuddy/skills/bench-report/scripts/gen_perf_report.py test/rrect/bench_rrect.py
"""

import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                 ".codebuddy", "skills", "bench-report", "scripts"))
import bench_base

bench_base.STABLE_TIMEOUT_SEC = 120.0
bench_base.SAMPLE_AFTER_STABLE_SEC = 10.0
bench_base.COOLDOWN_SEC = 8.0

CONFIGS = [
    ("rrect-baseline", "../TGFX_WT_2"),
    ("rrect-candidate", "../TGFX_WT_0"),
]
DISPLAY_LABELS = {
    "rrect-baseline": "baseline",
    "rrect-candidate": "candidate",
}
COMMON_BENCH_NAMES = [
    "ParticleBench-Rect",
    "ParticleBench-AAComplexRRect",
    "ParticleBench-RRect",
    "ParticleBench-PathRRect",
]
CANDIDATE_ONLY_BENCH_NAMES = [
    "ParticleBench-SmoothRRect",
    "ParticleBench-SmoothPathRRect",
]
BENCH_NAMES = [
    "ParticleBench-Rect",
    "ParticleBench-AAComplexRRect",
    "ParticleBench-SmoothRRect",
    "ParticleBench-RRect",
    "ParticleBench-PathRRect",
    "ParticleBench-SmoothPathRRect",
]
RUNS = 5
REPORT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PERF_RRECT.md")

CASE_PATHS = {
    "ParticleBench-Rect": "AARectsVertexProvider（基础参考）",
    "ParticleBench-AAComplexRRect": "AAComplexRRectsVertexProvider",
    "ParticleBench-RRect": "AARRectsVertexProvider",
    "ParticleBench-SmoothRRect": "SmoothRRectsVertexProvider",
    "ParticleBench-PathRRect": "DrawPath（普通 RRect 自动回退）",
    "ParticleBench-SmoothPathRRect": "DrawPath（平滑 RRect 自动回退）",
}


def names_for(label):
    if label == "rrect-candidate":
        return BENCH_NAMES
    return COMMON_BENCH_NAMES


def get_commits():
    commits = {}
    for label, tgfx_dir in CONFIGS:
        abs_dir = os.path.normpath(os.path.join(bench_base.PROJECT_ROOT, tgfx_dir))
        if not os.path.isdir(abs_dir):
            raise RuntimeError(f"tgfx 路径不存在: {abs_dir}")
        commits[label] = subprocess.check_output(
            ["git", "-C", abs_dir, "rev-parse", "--short", "HEAD"], text=True).strip()
    return commits


def fmt_change(base, value):
    diff = value - base
    if base == 0:
        return "n/a"
    sign = "+" if diff >= 0 else ""
    return f"{sign}{diff:.2f} ({sign}{diff / base * 100:.2f}%)"


def write_summary_table(lines, title, headers, rows):
    lines.extend(["", title, "", "| " + " | ".join(headers) + " |",
                  "|" + "|".join(["---"] + ["---:"] * (len(headers) - 1)) + "|"])
    lines.extend("| " + " | ".join(row) + " |" for row in rows)


def write_report(results_by_label, rt_by_label, bench_names):
    labels = [label for label, _ in CONFIGS if label in results_by_label]
    commits = get_commits()
    lines = [
        "# RRect 绘制性能测试报告",
        "",
        "## 1 背景",
        "",
        "测量普通 Rect、专用 RRect 绘制和通用 DrawPath 绘制的性能。Rect 作为无圆角基础参考。"
        "baseline 不包含平滑度和 SmoothRRectsVertexProvider，因此平滑用例只在 candidate 上测量；"
        "其余四类用例使用相同输入做双分支对照，不用 Rect 的 FPS 差值推算单次 RRect 成本。",
        "",
        "测试数据只适用于本报告的微基准场景，不代表正式应用的整帧性能。",
        "",
        "## 2 测试方案",
        "",
        "| 用例 | 目标绘制路径 | 测试配置 |",
        "|---|---|---|",
    ]
    for name in BENCH_NAMES:
        configs = "baseline、candidate" if name in COMMON_BENCH_NAMES else "candidate"
        lines.append(f"| {name} | {CASE_PATHS[name]} | {configs} |")
    lines.extend([
        "",
        "所有用例均为填充、抗锯齿绘制。粒子尺寸为 4～14 乘以 density，随机种子和运动参数一致；"
        "普通单半径用例的半径为宽度的 25%，复杂用例四角半径按宽高分别取 "
        "(15%,20%)、(25%,15%)、(20%,30%)、(30%,20%)，平滑用例的 smoothness 为 0.6。"
        "DrawPath 用例仍调用 Canvas::drawRRect()。一个角的 X/Y 半径分别为宽度的 1% 和高度的 25%，"
        "其余三角半径为宽度的 25%。普通 RRect 通过小半径回退，平滑 RRect 通过长短轴比回退；"
        "baseline 在 Canvas 层回退，candidate 在 RenderContext 层选择 RRectDrawType::Path。"
        "",
        f"每个用例每配置运行 {RUNS} 轮。每轮最多等待 120 秒达到稳定，稳定后采样 10 秒，"
        "fps 取窗口内 PERF 采样的平均值，drawCount 取窗口内最后一个值；轮间冷却 8 秒。"
        "可按配置和用例分段运行，最终从同一批日志重建报告。测试使用 Release 构建和独立构建目录，"
        "原始日志在报告生成后删除。",
        "",
        "## 3 结果汇总",
        "",
        "下表仅列有效轮的平均值；变化为 candidate 减 baseline，格式为绝对值（百分率）。",
    ])
    base_label, cand_label = labels
    rows = []
    for name in COMMON_BENCH_NAMES:
        b = bench_base.summarise(results_by_label[base_label].get(name, []))
        c = bench_base.summarise(results_by_label[cand_label].get(name, []))
        if b and c:
            rows.append([name, f"{b[0]:.2f}", f"{c[0]:.2f}", fmt_change(b[0], c[0]),
                         f"{b[1]:.0f}", f"{c[1]:.0f}", fmt_change(b[1], c[1])])
        else:
            rows.append([name, "-", "-", "数据不完整", "-", "-", "-"])
    write_summary_table(lines, "### 3.1 双分支对照用例",
                        ["用例", "baseline fps", "candidate fps", "fps 变化",
                         "baseline count", "candidate count", "count 变化"], rows)
    rows = []
    for name in CANDIDATE_ONLY_BENCH_NAMES:
        c = bench_base.summarise(results_by_label[cand_label].get(name, []))
        rows.append([name, f"{c[0]:.2f}" if c else "-", f"{c[1]:.0f}" if c else "-"])
    write_summary_table(lines, "### 3.2 candidate 新增用例",
                        ["用例", "candidate fps", "candidate count"], rows)
    lines.extend(["", "## 4 详细数据"])
    config_dirs = dict(CONFIGS)
    for index, label in enumerate(labels, 1):
        display = DISPLAY_LABELS[label]
        lines.extend([
            "",
            f"### 4.{index} {display}",
            "",
            f"TGFX_DIR={config_dirs[label]}，提交 {commits[label]}，构建目录 "
            f"cmake-build-bench-{label}。",
        ])
        for name in names_for(label):
            runs = results_by_label[label].get(name, [])
            lines.extend(["", f"#### {name}", ""])
            lines.extend(["| 轮次 | 状态 | fps | drawCount |", "|---|---|---:|---:|"])
            for run_index, result in enumerate(runs, 1):
                if result.failed:
                    lines.append(f"| Run{run_index} | 失败：{result.reason} | - | - |")
                else:
                    lines.append(f"| Run{run_index} | 有效 | {result.fps:.2f} | "
                                 f"{result.draw_count} |")
            valid = [result for result in runs if not result.failed]
            if valid:
                fps_values = [result.fps for result in valid]
                count_values = [result.draw_count for result in valid]
                suffix = f"（{len(valid)} 轮有效）" if len(valid) != len(runs) else ""
                lines.append(f"| 平均{suffix} | - | {sum(fps_values) / len(valid):.2f} | "
                             f"{sum(count_values) / len(valid):.0f} |")
                lines.append(f"| 最小 | - | {min(fps_values):.2f} | {min(count_values)} |")
                lines.append(f"| 最大 | - | {max(fps_values):.2f} | {max(count_values)} |")
            else:
                lines.append("| 平均 | 无有效数据 | - | - |")
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as fp:
        fp.write("\n".join(lines) + "\n")
    print(f"\n报告已写入: {REPORT_PATH}", flush=True)


def run_case(label, tgfx_dir, name):
    binary = bench_base.configure_and_build(label, tgfx_dir)
    if binary is None:
        raise RuntimeError(f"[{label}] 构建失败")
    results, aborted = bench_base.run_bench_name(binary, label, name, RUNS)
    if aborted:
        raise RuntimeError(f"[{label}] {name} 连续失败，停止测试")
    return results


def cleanup_logs(labels):
    for label in labels:
        shutil.rmtree(os.path.join(bench_base.PROJECT_ROOT, "runs", label), ignore_errors=True)
    shutil.rmtree(os.path.join(os.path.dirname(bench_base.__file__), "__pycache__"),
                  ignore_errors=True)
    print("原始日志与 Python 缓存已清理", flush=True)


def main():
    selected_label = os.environ.get("BENCH_CONFIG")
    selected_name = os.environ.get("BENCH_CASE")
    if selected_label or selected_name:
        if not selected_label or not selected_name:
            raise RuntimeError("BENCH_CONFIG 和 BENCH_CASE 必须同时设置")
        config_dirs = dict(CONFIGS)
        if selected_label not in config_dirs:
            raise RuntimeError(f"未知配置: {selected_label}")
        if selected_name not in names_for(selected_label):
            raise RuntimeError(f"[{selected_label}] 不适用用例: {selected_name}")
        run_case(selected_label, config_dirs[selected_label], selected_name)
        print(f"分段完成: [{selected_label}] {selected_name}", flush=True)
        return

    results_by_label = {}
    for label, tgfx_dir in CONFIGS:
        results_by_label[label] = {}
        for name in names_for(label):
            results_by_label[label][name] = run_case(label, tgfx_dir, name)
    write_report(results_by_label, {}, BENCH_NAMES)
    cleanup_logs(results_by_label.keys())


if __name__ == "__main__":
    main()
