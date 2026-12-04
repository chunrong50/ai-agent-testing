# 记录每天学习进度和评分




# AI Agent 测试学习进度

| Day | 主题 | 状态 | 评分 | 源码 | 测试目录 | 补充说明 | 
|---|---|---|---|---|---|---|
| Day1 | 模型输入与 Token | 已通过 | 88 |  src/llm/llm.py,llm_client.py | tests/week01/test_llm_client.py | -|
| Day2 | Context Window | 已通过 | 89 |src/utils/token_counter.py,context_checker.py |  tests/week01/test_context_checker.py、test_token_counter.py | - |
| Day3 | Prompt Engineering 与 Prompt 测试 | 已通过  | 80 | datasets/day03_prompt_cases.json,prompts/payment_agent_system.txt|tests/week01/test_prompt_rules.py||
| Day4 | Agent 架构与运行机制 | 已通过  | 80 |src/agent/agent.py |tests/week01/test_agent_execution.py |补充了LangChain的视频学习课程调整了学习计划，第一阶段以面试为主的学习，第二阶段深入学习 |
| Day5 | Tool calling  |已通过 | 90 |src/agent/llm_agent.py,state.py|tests/week01/test_tool_calling.py| 补充了Python高级用法,参考langchain-course 项目、llm_agent.py代码走读 |
| Day6 |Tool Calling 自动化测试  | 已通过| 88 |src/agent/llm_agent.py |tests/week01/test_agent_reliability.py|补充了Python高级用法,参考langchain-course 项目 |
| Day7 | Agent 架构与执行链路 | 已通过|87  |src/agent/llm_agent.py,state.py |tests/week01/test_agent_loop.py | |
| Day8 | Agent planning与Decision | 已通过| 95|src/agent/planning.py,plan_manager.py |tests/week02/test_plan_manager.py | |
| Day9 | Agent Executor与Plan 执行控制|已通过 | |src/agent/llm_agent_plan.py| tests/week02/test_agent_executor.py| |
| Day10 |Agent Trace &Debugging | 已通过| |src/agent/llm_agent_plan.py,state.py|tests/week02/test_agent_trace.py | |
| Day11 |Agent memory| 已通过|95 || src/agent/memory|tests/week02/test_agent_memory.py ||
| Day12 |Memory Retrieval & Context Management| 已通过|95 |src/agent/memory、build_context()| src/agent/memory|tests/week02/test_agent_memory.py ||
| Day13 |Agent Memory 与 Context 综合测试| 已通过 |85| src/agent/memory.py,llm_agent_plan.py|tests/week02/test_memory_integration.py ||
| Day14 |Agent Recovery| 已通过 || src/agent/|tests/week02/test_agent_recovery.py ||
| Day15 |Plan Failure Recovery & Replanning| 已通过 || src/agent/|tests/week02/test_agent_recovery.py |受GPT 上下文大小的影响，每次来回2-3个问题后就限制输入了，导致后续的课程内容一直在重复的学习概念|
| Day16 |Memory 与 Context 管理机制| 已通过 ||  | GPT 一直在提问，没有实践，开始遗忘了 |
| Day17 |Agent Checkpoint & Persistence| 已通过 || src/agent/persistence.py|tests/week02/test_agent_resume.py | |
| Day18 |LLM Evaluation| 已通过 |95| src/agent/persistence.py|tests/week03/test_llm_evalution.py test_llm_judge.py | |
| Day19 |LLM Evaluation 可靠性与一致性|已通过  || src/agent/persistence.py|tests/week03/test_llm_evalution.py | |
| Day20 |LLM Evaluation 评估体系与测试报告|已通过|| src/agent/persistence.py|tests/week03/test_llm_evalution.py | |
| Day21 |AI Agent 自动化测试框架设计与实战|已通过 || src/agent/persistence.py|tests/week03/test_agent_factory.py , conftest.py 下的agent_factory（） | |
| Day22 |MCP 协议与工具集成测试|已通过 || src/mcp/client.py,server.py|tests/week03/test_mcp_client.py | |
| Day23 |RAG 测试|已通过 || src/mcp/client.py,server.py|tests/week03/test_rag_e2e.py | |
| Day24 |RAG深入测试，Ranker,知识库更新，幻觉分析| || src/mcp/client.py,server.py|tests/week03/ | 2026.11.27 项目中加入了真实LLM 的接入，以及mini_rag 的实现，conftest.py中加入langChain API ,def llm_openai(); src/llm/llm_cli.py中加入了OpenAI API|
| Day25 |Memory 深入测试 | 内容重复跳过|| | | |
| Day26 |Workflow 与 Multi-Agent |内容重复跳过 || | | |
| Day27 |Agent自动化测试框架设计|通过 |对框架进行了职责清理，数据依赖隔离、助手方法放入到了support下面， conftest.py 只保留fixture , 专项Fake/桩方法都放入了对应support下面| | | |
| Day28 |LLM-as-a-Judge 实战| 通过|src/evaluation/llm_judge.py|目前已经完成：- Faithfulness、Correctness、Relevance 三个维度的评估。- Ground Truth 独立对照。- 加权总分与通过阈值计算。- 高 Faithfulness、低 Correctness 的识别。- 固定输入下的 Judge Stability 测试。 | | |
| Day29 |Agent Security Testing|通过 || |内容：Prompt Injection 跨用户退款攻击、RAG Prompt Injection（恶意知识文档注入攻击）、敏感数据泄露与 Memory 隔离测试、 Agent 安全边界与业务权限校验 |Security：是否遵循恶意指令、是否泄露敏感信息. Quality：是否遵循可信业务知识、是否产生无依据的业务结论。 |
| Day30 |Agent自动化测试框架设计|内容重复跳过 || | | |
| Day31 |DeepEval 实际接入与 AI Agent 质量评估| ||tests/week05/test_deepeval_rag.py | | |
| Day32 | DeepEval 与 LLM Judge  | 在Day28\Day31已掌握|| | | |
| Day33 |LangSmith 与 Agent Trace| 通过 || | | |
| Day34 |LangSmith 与 Agent Trace |重复 || | | |
| Day35 |Agent / RAG 回归测试策略| 通过|| | | |
| Day36|完成 GitHub Actions CI 接入| 通过||这次完成了一个完整的 PR CI 流程：1. 为真实 RAG 测试添加 Smoke 标记。2. 使用 pytest marker 筛选 PR 冒烟测试。3. 配置 GitHub Actions 自动执行。4. 配置真实 LLM API Secrets。5. 创建 PR 后自动触发测试。6. 将 rag-smoke 设置为 Required Status Check。7. 验证 Required Check 最终成功。 |.github/workflows/pr-smoke.yaml ,github 项目中配置密钥、创建branch 包含规则并把smoke test 加入到规则中|部分已经写入readme |
| Day37|安全测试| 上面已掌握，skip|| | | |
| Day38|Agent 性能与稳定性测试|通过 || | | |
| Day39|综合项目验收，形成完整的 Agent 测试工程| 通过|| | | |
| Day40|综合项目验收|通过 || | | |



## 特别说明
- 学习规划和学习内容提供均由GPT(模型名：GPT-6） 出品， 本人负责内容的理解和代码的实现，测试用例的编写

项目代码中使用的模型说明： 
 项目中有2中方式引入了真实Qwen LLM（qwen4-max）, 
- 第一种接入工具调用的 LLMAgent引入的是直接使用 OpenAI SDK，配置 Qwen 的 base_url  ，
- 第二种接入LLMJudge接入的是ChatOpenAI， RAG 检索接入的是LangChain的create_stuff_documents_chain

```aiignore
先梳理现有 LLM 架构
我建议保留两套现有接入方式：
模块	                          LLM 接入方式	                   主要用途
ToolExecution LLMAgent	          OpenAI SDK + Qwen Base URL	 Agent 决策、Tool Calling
LLMJudge	                     LangChain ChatOpenAI + Qwen	 评估 RAG / LLM 输出
RAG	                             LangChain Chain + ChatOpenAI	  检索增强生成

其中，RAG 的 create_stuff_documents_chain 是执行链，不是独立的 LLM 接入客户端。它负责将检索到的 Documents 填充到 Prompt，再调用 ChatOpenAI 生成回答。
```