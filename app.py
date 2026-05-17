from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.agent import TestAssistantAgent, results_to_dicts


SAMPLE_TEXT = """用户在 Android 低端机点击提交订单后页面卡顿 8 秒，偶尔提示接口超时。
未登录用户通过复制接口 URL 可以看到订单详情，疑似存在越权访问风险。
批量导入客户数据后出现重复记录，刷新页面后部分字段丢失。
iOS 旧版本 WebView 中优惠券弹窗无法关闭，影响下单流程。"""


st.set_page_config(page_title="AI Test Agent", page_icon="AI", layout="wide")

st.title("AI Test Agent 自动化测试助手")
st.caption("自动分类缺陷、生成摘要、推断根因、补充测试用例，并估算 token 与效率提升。")

left, right = st.columns([1.1, 0.9])

with left:
    st.subheader("输入测试任务")
    uploaded_file = st.file_uploader("上传 CSV（必须包含 text 列）", type=["csv"])
    text_area = st.text_area("或直接粘贴多条任务（一行一条）", SAMPLE_TEXT, height=220)
    run_button = st.button("运行 Agent 分析", type="primary", use_container_width=True)

with right:
    st.subheader("演示说明")
    st.write(
        "本项目用 Agent 流程模拟真实测试工作：读取任务、自动分类、判断优先级、生成摘要、"
        "推断根因、生成测试用例和自动化脚本建议。适合截图或录屏展示 AI 自动处理效果。"
    )


def read_tasks() -> list[str]:
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        if "text" not in df.columns:
            st.error("CSV 文件必须包含 text 列")
            return []
        return df["text"].dropna().astype(str).tolist()
    return [line.strip() for line in text_area.splitlines() if line.strip()]


if run_button:
    tasks = read_tasks()
    if tasks:
        agent = TestAssistantAgent()
        results, metrics = agent.process_batch(tasks)
        result_df = pd.DataFrame(results_to_dicts(results))

        st.divider()
        st.subheader("量化结果")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("任务数", metrics["task_count"])
        c2.metric("总 token", metrics["total_tokens"])
        c3.metric("节省时间", f"{metrics['saved_minutes']} 分钟")
        c4.metric("效率提升", f"{metrics['efficiency_improvement_percent']}%")

        chart_data = result_df.groupby("category", as_index=False).size()
        chart = px.bar(chart_data, x="category", y="size", text="size", title="任务自动分类分布")
        st.plotly_chart(chart, use_container_width=True)

        st.subheader("Agent 输出明细")
        display_columns = [
            "task_id",
            "category",
            "priority",
            "summary",
            "root_cause_hint",
            "test_cases",
            "automation_hint",
            "input_tokens",
            "output_tokens",
        ]
        st.dataframe(result_df[display_columns], use_container_width=True, hide_index=True)

        csv_bytes = result_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "下载分析结果 CSV",
            csv_bytes,
            file_name="ai_test_agent_results.csv",
            mime="text/csv",
            use_container_width=True,
        )
