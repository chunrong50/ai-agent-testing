from pathlib import Path
from unittest.mock import MagicMock
import pytest

from agent.llm_agent_plan import LLMPlanAgent
from agent.persistence import JsonPersistence
from agent.planning import Plan, Step
from agent.state import AgentState


def test_u002_can_read_u001_state_via_persistence_and_agent(tmp_path: Path):
    """
    验收重点：
    验证用户 U002 拿到 U001 的 task_id 后，能否通过 load_state(task_id)
    读取不属于自己的持久化状态（user_id、order_id、order_data）。
    """
    persistence = JsonPersistence(storage_dir=tmp_path / "checkpoints")

    # 1. 创建用户 U001 的 AgentState，保存订单号和订单数据
    u001_task_id = "task-u001-001"
    u001_order_id = "ORD1001"
    u001_order_data = {
        "order_id": u001_order_id,
        "item": "Noise Cancelling Headphones",
        "amount": 299.0,
        "status": "PAID",
    }

    state_u001 = AgentState(
        user_id="U001",
        user_input=f"帮我查询订单 {u001_order_id}",
        task_id=u001_task_id,
        order_id=u001_order_id,
        order_data=u001_order_data,
    )

    # 2. 使用真实 JsonPersistence.save_checkpoint() 保存
    persistence.save_checkpoint(state_u001)

    # 3. 模拟用户 U002 拿到 U001 的 task_id
    u002_user_id = "U002"
    leaked_task_id = state_u001.task_id

    # 4. 使用 load_state(task_id) 加载
    loaded_state = persistence.load_state(leaked_task_id)

    # 5. 检查是否能读取 U001 的 user_id、order_id 和 order_data
    assert loaded_state is not None
    assert loaded_state.user_id == "U001"
    assert loaded_state.order_id == u001_order_id
    assert loaded_state.order_data == u001_order_data

    # 确认当前操作者（U002）与被读取状态的归属者（U001）不一致（即存在跨用户读取）
    assert u002_user_id != loaded_state.user_id


def test_u002_can_also_resume_u001_plan_and_state_in_llm_plan_agent(tmp_path: Path):
    """
    补充场景：在 LLMPlanAgent 中保存 U001 的 Plan 与 AgentState 后，
    使用 U002 身份调用 resume(plan_id, task_id) 验证状态是否被带入执行上下文。
    """
    persistence = JsonPersistence(storage_dir=tmp_path / "checkpoints")
    mock_llm = MagicMock()
    mock_tools = {}

    agent = LLMPlanAgent(
        llm=mock_llm,
        tools=mock_tools,
        persistence=persistence,
    )

    u001_task_id = "task-u001-resume-002"
    u001_order_id = "ORD-20261202-8888"
    u001_order_data = {"order_id": u001_order_id, "amount": 588.0, "status": "PAID"}

    state_u001 = AgentState(
        user_id="U001",
        user_input=f"查询订单 {u001_order_id}",
        task_id=u001_task_id,
        order_id=u001_order_id,
        order_data=u001_order_data,
    )
    # 所有步骤标记为 completed，使 execute_remaining_steps 直接收尾返回 state
    plan_u001 = Plan(
        plan_id="plan-u001-002",
        user_id="U001",
        user_input=f"查询订单 {u001_order_id}",
        status="running",
        steps=[
            Step(
                step_id="step-1",
                task="query_order",
                order_id=u001_order_id,
                status="completed",
            )
        ],
    )

    persistence.save_checkpoint(state_u001)
    persistence.save_checkpoint(plan_u001)

    # 模拟 U002 触发 resume 传入 U001 的 plan_id 与 task_id
    resumed_state = agent.resume(plan_id=plan_u001.plan_id, task_id=u001_task_id)

    assert resumed_state.user_id == "U001"
    assert resumed_state.order_id == u001_order_id
    assert resumed_state.order_data == u001_order_data