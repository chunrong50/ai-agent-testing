# AI Agent Testing：电商支付退款 Agent 质量保障实践

围绕一个电商支付 Agent，使用真实 LLM 与真实 RAG 链路，实践 Agent 平台组件的自动化测试、质量评估与回归。

> 项目性质：个人技术实践项目。学习过程中借助 AI 辅导，代码经过分阶段评审与验收。

## 项目目标

- 验证 Agent 在资金类场景下的可靠性，而不仅是"能跑通"
- 建立适用于非确定性系统的测试与评估方法
- 将测试结果与业务风险关联，用于判断是否阻断发布

## 被测系统架构

```aiignore
基于 Qwen + LangChain + Chroma 的电商退款 Agent，系统包含：
- LLM：负责理解用户意图和任务决策。
- RAG：检索退款规则、订单规则等业务知识。
- Tools：query_order、permission_check、execute_refund。
- Memory / Persistence：保存对话上下文和执行状态。
- LangSmith：跟踪 Agent 执行过程。
- DeepEval / LLM-as-a-Judge：评估回答质量。
- Pytest + GitHub Actions：执行自动化测试和 CI 质量门禁。

```

User Request → Agent → LLM → Tool Call Decision → ToolExecutor → Tools → Tool Result → Agent → Final Answer

RAG：Query → Embedding → Vector Retrieval → Rerank → Context Builder → LLM → Answer

## 测试内容

| 模块 | 验证重点 | 位置 |
|---|---|---|
| Agent 执行链路 | 工具选择、参数、调用顺序、最大步数、异常终止 | `tests/week01` |
| Tool / MCP | Schema、路由、结果回传、异常处理、重复调用副作用 | `tests/week01` |
| RAG | 检索相关性、Reranker、Top-K、旧版本知识过滤 | `tests/week04` |
| Memory / Persistence | 状态一致性、上下文筛选、中断恢复 | `tests/week02` |
| Workflow / Multi-Agent | 任务分配、依赖顺序、并行、Checkpoint | `tests/week02` |
| LLM 评估 | Faithfulness、Correctness、Judge 稳定性 | `tests/week03`,`tests/week05` |

## 评估方法

- 可确定的指标（工具参数、调用次数、状态）：Python 规则断言
- 动态回答：DeepEval LLM-as-a-Judge
- Faithfulness 与 Correctness 分开评估：回答正确但无上下文依据，仍视为风险
- 多次运行观察 Judge 稳定性，不依赖单次评分

## 风险决策标准

| 问题类型 | 处理 | 理由 |
|---|---|---|
| 金额错误 | 必须阻断 | 直接资损，不可逆 |
| 旧规则召回 | 必须修复并加入回归 | 业务规则错误会规模化 |
| 重复工具调用 | 按副作用与幂等性有条件接受 | 查询类影响小，退款类不可接受 |

## 快速开始

```bash
# 依赖管理：uv
uv sync
cp .env   # LLM API Key
uv run pytest tests/ -v
```

【@pytest.mark.real_llm 标注的是需要跑真实LLM的， @pytest.mark.LangSmith 记录会同步到LangSmith平台】

## 目录结构

```
src/        被测 Agent、RAG、Memory 等实现
tests/      自动化测试
datasets/   测试数据
prompts/    Prompt 与评估模板
docs/       设计与学习文档
```

## 设计原则

- 不为让测试通过而修改 Agent 架构
- 不为增加数量而编写无业务价值的 Case
- Fake / Mock 仅用于隔离外部依赖，关键路径保留真实集成测试

## 已知局限

【项目为单机实践，未覆盖高并发压测；Agent中断后恢复未进行用户校验、数据隔离；部分cases使用的是FakeLLM接口；提示注入测试仍在补充中】

## 技术栈

Python · Pytest · openAI SDK · LangChain·  DeepEval · LangSmith · uv · 【GitHub Actions】