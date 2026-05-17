from __future__ import annotations


def estimate_tokens(text: str) -> int:
    """A practical Chinese/English mixed token estimate for demos."""
    if not text:
        return 0
    chinese_chars = sum(1 for char in text if "\u4e00" <= char <= "\u9fff")
    other_chars = len(text) - chinese_chars
    return max(1, int(chinese_chars * 1.1 + other_chars / 4))


def estimate_efficiency(task_count: int, input_tokens: int, output_tokens: int) -> dict:
    manual_minutes = task_count * 12
    agent_minutes = max(1, task_count * 2)
    saved_minutes = max(0, manual_minutes - agent_minutes)
    improvement = round(saved_minutes / manual_minutes * 100, 1) if manual_minutes else 0

    return {
        "task_count": task_count,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "manual_minutes": manual_minutes,
        "agent_minutes": agent_minutes,
        "saved_minutes": saved_minutes,
        "efficiency_improvement_percent": improvement,
    }
