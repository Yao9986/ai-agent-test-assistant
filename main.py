from __future__ import annotations

import argparse
import csv
from pathlib import Path

from src.agent import TestAssistantAgent


DEFAULT_TASKS = [
    "用户在 Android 低端机点击提交订单后页面卡顿 8 秒，偶尔提示接口超时。",
    "未登录用户通过复制接口 URL 可以看到订单详情，疑似存在越权访问风险。",
    "批量导入客户数据后出现重复记录，刷新页面后部分字段丢失。",
    "iOS 旧版本 WebView 中优惠券弹窗无法关闭，影响下单流程。",
]


def load_tasks(csv_path: Path | None) -> list[str]:
    if not csv_path:
        return DEFAULT_TASKS

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if "text" not in reader.fieldnames:
            raise ValueError("CSV 文件必须包含 text 列")
        return [row["text"] for row in reader if row.get("text")]


def render_report(results, metrics: dict) -> str:
    lines = [
        "# AI Test Agent 自动分析报告",
        "",
        "## 量化结果",
        "",
        f"- 处理任务数：{metrics['task_count']} 条",
        f"- 估算输入 token：{metrics['input_tokens']}",
        f"- 估算输出 token：{metrics['output_tokens']}",
        f"- 估算总 token：{metrics['total_tokens']}",
        f"- 人工处理预估：{metrics['manual_minutes']} 分钟",
        f"- Agent 处理预估：{metrics['agent_minutes']} 分钟",
        f"- 节省时间：{metrics['saved_minutes']} 分钟",
        f"- 效率提升：{metrics['efficiency_improvement_percent']}%",
        "",
        "## 明细",
        "",
    ]

    for item in results:
        lines.extend(
            [
                f"### 任务 {item.task_id}",
                "",
                f"- 原始输入：{item.original_text}",
                f"- 自动分类：{item.category}",
                f"- 优先级：{item.priority}",
                f"- 摘要：{item.summary}",
                f"- 根因提示：{item.root_cause_hint}",
                "- 自动生成测试用例：",
                "",
                item.test_cases,
                "",
                f"- 自动化建议：`{item.automation_hint}`",
                f"- Token：输入 {item.input_tokens}，输出 {item.output_tokens}",
                "",
            ]
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="AI/Agent 测试任务自动处理演示")
    parser.add_argument("--csv", type=Path, help="包含 text 列的 CSV 文件路径")
    parser.add_argument("--output", type=Path, default=Path("outputs/report.md"), help="报告输出路径")
    args = parser.parse_args()

    tasks = load_tasks(args.csv)
    agent = TestAssistantAgent()
    results, metrics = agent.process_batch(tasks)
    report = render_report(results, metrics)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")

    print(report)
    print(f"\n报告已生成：{args.output.resolve()}")


if __name__ == "__main__":
    main()
