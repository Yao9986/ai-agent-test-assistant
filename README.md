# AI Test Agent 自动化测试助手

这是一个完整可运行的 Python AI/Agent 演示项目，适合用于展示“AI/Agent 自动化处理任务”的成果。项目模拟测试工程师的日常工作流：输入缺陷描述或测试任务后，Agent 会自动完成分类、优先级判断、摘要生成、根因提示、测试用例生成、自动化脚本建议，并估算 token 消耗和效率提升。

## 项目痛点

在研发测试流程中，测试人员经常需要人工阅读大量缺陷描述、判断问题类型、拆解测试场景、补充回归用例并准备自动化验证脚本。这个过程重复度高、耗时长，而且不同人员的分类和用例质量不稳定。

本项目将这些步骤封装为一个轻量 Agent 流程，用于展示 AI 在测试提效中的实际价值。

## 核心能力

- 自动分类文本：识别安全风险、性能问题、兼容问题、数据问题、功能缺陷、文档/体验等类型。
- 自动判断优先级：根据“崩溃、越权、超时、数据丢失”等关键词判断 P0-P3。
- 自动生成摘要：把原始缺陷描述压缩为适合日报、工单或评审使用的简短摘要。
- 自动推断根因方向：给出接口、鉴权、缓存、数据库、兼容性等排查建议。
- 自动生成测试用例：覆盖正常路径、异常路径、回归路径和专项测试路径。
- 自动化脚本建议：根据问题类型推荐 pytest、Playwright、Locust 等自动化命令。
- 量化 token 与效率：估算输入/输出 token、人工耗时、Agent 耗时和效率提升。
- 可视化演示界面：通过 Streamlit 展示指标卡片、分类图表和明细表格，方便截图或录屏。

## 目录结构

```text
ai-agent-test-assistant/
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_tasks.csv
└── src/
    ├── __init__.py
    ├── agent.py
    └── metrics.py
```

## 安装依赖

```bash
cd ai-agent-test-assistant
python -m venv .venv

# 如果 Windows 中 python 指向商店占位程序，可以使用：
py -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## 命令行运行

使用内置示例数据：

```bash
python main.py
```

使用 CSV 文件：

```bash
python main.py --csv data/sample_tasks.csv --output outputs/report.md
```

如果 Windows 中 `python` 命令不可用，可以改用：

```bash
py main.py
py main.py --csv data/sample_tasks.csv --output outputs/report.md
```

运行后会在终端输出完整分析报告，并生成：

```text
outputs/report.md
```

## 图形界面演示

```bash
streamlit run app.py
```

浏览器会打开本地页面，通常地址为：

```text
http://localhost:8501
```

你可以直接点击“运行 Agent 分析”，也可以上传包含 `text` 列的 CSV 文件。页面会展示：

- 处理任务数
- 估算 token 数
- 节省时间
- 效率提升百分比
- 自动分类柱状图
- Agent 输出明细表
- CSV 结果下载按钮

这些内容可以直接截图或录屏，用于申请材料展示。

## 示例输入

```text
用户在 Android 低端机点击提交订单后页面卡顿 8 秒，偶尔提示接口超时。
未登录用户通过复制接口 URL 可以看到订单详情，疑似存在越权访问风险。
批量导入客户数据后出现重复记录，刷新页面后部分字段丢失。
iOS 旧版本 WebView 中优惠券弹窗无法关闭，影响下单流程。
```

## 示例输出

```text
任务 1
自动分类：性能问题
优先级：P1
摘要：P1 性能问题：用户在 Android 低端机点击提交订单后页面卡顿 8 秒，偶尔提示接口超时。
根因提示：重点检查数据库索引、分页策略、缓存命中率、批量任务和外部接口耗时。
自动生成测试用例：
正常路径：使用合法输入完成一次完整流程，确认结果符合预期。
异常路径：构造缺失字段、非法参数或接口失败，确认系统给出明确反馈。
回归路径：复现历史相似缺陷，确认修复不会影响已有功能。
压测路径：使用 100/500/1000 条数据批量执行，记录 P95 响应时间。
自动化建议：locust -f tests/performance/locustfile.py --users 100 --spawn-rate 10
```

## 量化效果示例

以内置 4 条任务为例：

| 指标 | 数值 |
| --- | --- |
| 处理任务数 | 4 条 |
| 人工处理预估 | 48 分钟 |
| Agent 处理预估 | 8 分钟 |
| 节省时间 | 40 分钟 |
| 效率提升 | 83.3% |

token 估算逻辑位于 `src/metrics.py`。项目使用中英文混合文本的简化估算方式：

- 中文字符约按 1.1 token 估算
- 英文和符号约按 4 字符 1 token 估算

该方式适合申请材料中的演示估算。如果后续接入真实大模型 API，可以用 API 返回的 usage 字段替换当前估算值。

## 可写入申请表的成果描述

我构建了一个 AI Test Agent 自动化测试助手，用于解决测试人员在缺陷分类、摘要整理、根因分析和测试用例补充中的重复劳动问题。系统支持输入缺陷文本或 CSV 批量任务，Agent 会自动完成问题分类、优先级判断、摘要生成、根因提示、测试用例生成和自动化脚本建议，并通过 Streamlit 页面展示任务分布、token 消耗和效率提升指标。以内置示例任务测算，4 条测试任务从人工预估 48 分钟压缩到 Agent 处理约 8 分钟，效率提升约 83.3%，适合接入研发测试流程或 CI 流水线进一步扩展。

## 后续扩展方向

- 接入 OpenAI、通义千问、豆包或小米内部大模型接口，让摘要和测试用例生成更自然。
- 接入 GitHub Actions，在 PR 提交后自动分析变更并生成测试建议。
- 接入 Jira、飞书或企业微信，把分析结果自动回写到缺陷工单。
- 增加 Playwright 或 pytest 示例测试工程，实现从分析到执行的闭环。

## 上传到 GitHub 的详细步骤

1. 在 GitHub 创建远程仓库

   打开 GitHub，点击右上角 `+`，选择 `New repository`。

   推荐仓库名：

   ```text
   ai-agent-test-assistant
   ```

   选择 `Public` 或 `Private`，不要勾选自动生成 README，因为本项目已经包含 README。

2. 初始化本地 Git 仓库

   如果当前目录还不是 Git 仓库：

   ```bash
   cd ai-agent-test-assistant
   git init
   ```

   如果你是在已有仓库中创建的子目录，可以直接进入项目目录后继续提交。

3. 添加文件到暂存区

   ```bash
   git add .
   ```

4. 创建第一次提交

   ```bash
   git commit -m "Initial AI Test Agent demo"
   ```

5. 绑定远程仓库

   将下面地址替换为你自己的 GitHub 仓库地址：

   ```bash
   git remote add origin https://github.com/你的用户名/ai-agent-test-assistant.git
   ```

6. 推送到 GitHub

   ```bash
   git branch -M main
   git push -u origin main
   ```

7. 检查 GitHub 页面

   打开仓库页面，确认能看到以下文件：

   ```text
   app.py
   main.py
   requirements.txt
   README.md
   data/sample_tasks.csv
   src/agent.py
   src/metrics.py
   ```

## 常见问题

### 没有大模型 API Key 能运行吗？

可以。本项目默认使用本地 Agent 规则流程，不依赖外部 API，因此适合稳定演示。后续可以把 `src/agent.py` 中的摘要、根因和测试用例生成逻辑替换为真实大模型调用。

### 为什么说这是 Agent？

项目不是单次文本处理，而是把任务拆成多个自动化步骤：读取输入、分类、优先级判断、摘要、根因推断、测试用例生成、自动化建议、指标统计和报告输出。这种“多步骤自主处理流程”就是一个轻量级 Agent。

### 适合展示什么截图？

推荐截图 Streamlit 页面中的四个区域：

- 顶部输入框
- 量化指标卡片
- 分类柱状图
- Agent 输出明细表
