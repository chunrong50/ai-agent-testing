import os
from typing import Optional

import pytest
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from agent.llm_agent_compatible_openai import LLMAgent
from agent.llm_agent_plan import LLMPlanAgent
from llm.llm import OpenAICompatibleLLM, ToolCallingLLM
from tests.support.fake_components import FakeLLM
from tools.order_tool import OrderTool
from tools.permission_tool import PermissionTool
from tools.refund_tool import RefundTool


# ---------------------------------------------------------------------------
# 默认装配：与 Day 4 相同的 Tools（RefundTool 必须与 OrderTool 共用同一份订单数据）
# ---------------------------------------------------------------------------
@pytest.fixture
def build_default_agent(llm: Optional[ToolCallingLLM] = None,
                        orders: Optional[dict] = None) -> LLMAgent:
    # support real openAI LLM
    from src.tools.order_tool import OrderTool
    from src.tools.permission_tool import PermissionTool
    from src.tools.refund_tool import RefundTool

    order_tool = OrderTool(orders)
    tools = {"order": order_tool,
             "permission": PermissionTool(),
             "refund": RefundTool(order_tool.orders)}
    return LLMAgent(llm or OpenAICompatibleLLM(), tools)


@pytest.fixture
def llm_openai():
    """建议保留这个 Fixture，但要明确它的使用范围：
    - 普通 Unit Test：使用 FakeLLM。
    - Integration Test：按需使用真实模型。
    - E2E Test：根据测试目标决定是否连接真实模型。"""

    # 1. 加载环境变量
    load_dotenv()

    # 模型初始化
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL"),  # 替换为你实际使用的模型
        temperature=0.1,  # 温度拉低，让大模型严格遵照文档，减少幻觉
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL")
    )



@pytest.fixture
def env():
    order_tool=OrderTool()
    permission_tool=PermissionTool()
    refund_tool=RefundTool(order_tool.orders)
    tools={"query_order":order_tool,"permission_check":permission_tool,"execute_refund":refund_tool}
    return {"tools":tools,"orders":order_tool.orders}


@pytest.fixture
def agent_factory():
    # the agent not support real LLM
    def create_agent(llm_responses,order_tool=None,permission_tool=None,refund_tool=None,retriever=None):
        # 1. 初始化业务工具
        if order_tool is None:
            order_tool = OrderTool()
        if permission_tool is None:
            permission_tool = PermissionTool()

        tools={"query_order":order_tool,"permission_check":permission_tool,"execute_refund":RefundTool(order_tool.orders) if refund_tool is None else refund_tool}
        env={"tools":tools,"orders":order_tool.orders}

        # 2. 初始化 FakeLLM
        llm=FakeLLM(llm_responses)

        # 3. 初始化 Agent
        agent=LLMPlanAgent(llm,env["tools"],retriever=retriever)

        # 4. 返回 Agent
        return agent,llm,env


    return create_agent