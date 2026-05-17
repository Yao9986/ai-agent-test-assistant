from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

from .metrics import estimate_efficiency, estimate_tokens


CATEGORY_KEYWORDS = {
    "安全风险": ["登录", "权限", "越权", "token", "密码", "注入", "xss", "csrf", "鉴权"],
    "性能问题": ["慢", "卡顿", "超时", "并发", "大量", "延迟", "耗时", "内存", "cpu"],
    "兼容问题": ["浏览器", "机型", "android", "ios", "分辨率", "兼容", "版本"],
    "数据问题": ["数据", "同步", "丢失", "重复", "脏数据", "导入", "导出", "报表"],
    "功能缺陷": ["失败", "报错", "异常", "无法", "不能", "崩溃", "闪退", "错误"],
    "文档/体验": ["文案", "提示", "说明", "帮助", "引导", "体验", "不清楚"],
}

PRIORITY_KEYWORDS = {
    "P0": ["崩溃", "资金", "泄露", "支付失败", "无法登录", "生产", "线上"],
    "P1": ["失败", "报错", "越权", "超时", "丢失", "不可用"],
    "P2": ["慢", "兼容", "重复", "异常", "提示"],
}


@dataclass
class AgentResult:
    task_id: int
    original_text: str
    category: str
    priority: str
    summary: str
    root_cause_hint: str
    test_cases: str
    automation_hint: str
    input_tokens: int
    output_tokens: int


class TestAssistantAgent:
    """A lightweight agent pipeline for defect triage and test generation."""

    def process(self, text: str, task_id: int = 1) -> AgentResult:
        category = self.classify(text)
        priority = self.prioritize(text)
        summary = self.summarize(text, category, priority)
        root_cause_hint = self.infer_root_cause(text, category)
        test_cases = self.generate_test_cases(text, category)
        automation_hint = self.generate_automation_hint(category)
        output_text = "\n".join([summary, root_cause_hint, test_cases, automation_hint])

        return AgentResult(
            task_id=task_id,
            original_text=text,
            category=category,
            priority=priority,
            summary=summary,
            root_cause_hint=root_cause_hint,
            test_cases=test_cases,
            automation_hint=automation_hint,
            input_tokens=estimate_tokens(text),
            output_tokens=estimate_tokens(output_text),
        )

    def process_batch(self, texts: Iterable[str]) -> tuple[list[AgentResult], dict]:
        results = [self.process(text.strip(), index + 1) for index, text in enumerate(texts) if text.strip()]
        metrics = estimate_efficiency(
            len(results),
            sum(item.input_tokens for item in results),
            sum(item.output_tokens for item in results),
        )
        return results, metrics

    def classify(self, text: str) -> str:
        lowered = text.lower()
        scores = {
            category: sum(1 for keyword in keywords if keyword.lower() in lowered)
            for category, keywords in CATEGORY_KEYWORDS.items()
        }
        best_category, best_score = max(scores.items(), key=lambda item: item[1])
        return best_category if best_score > 0 else "待人工确认"

    def prioritize(self, text: str) -> str:
        lowered = text.lower()
        for priority, keywords in PRIORITY_KEYWORDS.items():
            if any(keyword.lower() in lowered for keyword in keywords):
                return priority
        return "P3"

    def summarize(self, text: str, category: str, priority: str) -> str:
        compact_text = text.replace("\n", " ").strip()
        if len(compact_text) > 56:
            compact_text = compact_text[:56] + "..."
        return f"{priority} {category}：{compact_text}"

    def infer_root_cause(self, text: str, category: str) -> str:
        hints = {
            "安全风险": "重点检查鉴权中间件、接口权限边界、敏感字段脱敏和 token 过期策略。",
            "性能问题": "重点检查数据库索引、分页策略、缓存命中率、批量任务和外部接口耗时。",
            "兼容问题": "重点检查前端适配、系统版本差异、WebView 能力和设备分辨率。",
            "数据问题": "重点检查幂等逻辑、事务边界、异步同步任务、导入导出字段映射。",
            "功能缺陷": "重点检查异常分支、接口返回码处理、参数校验和最近一次代码变更。",
            "文档/体验": "重点检查提示文案、空状态、错误反馈和用户操作路径。",
        }
        return hints.get(category, f"需要人工补充业务上下文后继续分析：{text[:36]}")

    def generate_test_cases(self, text: str, category: str) -> str:
        base_cases = [
            "正常路径：使用合法输入完成一次完整流程，确认结果符合预期。",
            "异常路径：构造缺失字段、非法参数或接口失败，确认系统给出明确反馈。",
            "回归路径：复现历史相似缺陷，确认修复不会影响已有功能。",
        ]
        category_cases = {
            "安全风险": "安全路径：分别使用无权限、低权限和过期 token 访问接口，确认无法越权。",
            "性能问题": "压测路径：使用 100/500/1000 条数据批量执行，记录 P95 响应时间。",
            "兼容问题": "兼容路径：覆盖 Chrome、Edge、Android、iOS 与低分辨率设备。",
            "数据问题": "数据路径：重复提交、并发提交和中断重试，确认数据不丢失不重复。",
            "功能缺陷": "边界路径：覆盖空值、超长文本、特殊字符和接口超时。",
            "文档/体验": "体验路径：覆盖新用户首次进入、错误状态和无数据状态。",
        }
        return "\n".join(base_cases + [category_cases.get(category, "探索路径：补充业务特定边界条件。")])

    def generate_automation_hint(self, category: str) -> str:
        commands = {
            "安全风险": "建议自动化：pytest tests/security -m auth --html=reports/security.html",
            "性能问题": "建议自动化：locust -f tests/performance/locustfile.py --users 100 --spawn-rate 10",
            "兼容问题": "建议自动化：playwright test tests/compat --project chromium --project webkit",
            "数据问题": "建议自动化：pytest tests/data_integrity --maxfail=1",
            "功能缺陷": "建议自动化：pytest tests/regression --maxfail=1 --disable-warnings",
            "文档/体验": "建议自动化：playwright test tests/ux --update-snapshots",
        }
        return commands.get(category, "建议自动化：pytest tests/regression")


def results_to_dicts(results: list[AgentResult]) -> list[dict]:
    return [asdict(item) for item in results]
