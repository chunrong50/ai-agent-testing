from agent.llm_agent_plan import LLMPlanAgent
from agent.planning import Step, Plan
from tests.support.fake_components import FakeLLM
from tests.support.responses import  text_response
from tests.support.fake_components import  TimeoutRetryOrderTool

'''
Day 9 保留以下 5 个测试：
编号	测试场景	核心验证
TC01	Step 执行成功	     状态是否正确更新为 completed
TC02	Step 执行失败 	  是否正确记录 failed，阻止不应执行的后续步骤
TC03	已完成 Step 恢复执行	 是否避免重复执行
TC04	技术异常发生	是否正确记录异常并处理执行状态
TC05	业务校验失败	是否终止后续退款和通知步骤
'''




def test_01_step_success_and_status_should_be_completed(agent_factory):
    step1=Step(step_id="step01",task="query_order",order_id="ORD1001")
    llm_responses=[Plan(steps=[step1]),text_response("订单 ORD1001 查询成功，订单已支付199.00")]
    agent, llm, env = agent_factory(llm_responses=llm_responses)
    state = agent.run("U001", "帮我查一下订单 ORD1001")

    assert state.step_states.get("query_order")=="completed"
    assert state.step_results["query_order"]["success"]==True
    assert agent.manager.plan.steps[0].status == "completed"

    assert "订单已支付199.00" in state.final_response



def test_02_step_failed_and_break_next_step_run(agent_factory):
    # 订单不存在，会终止后续step的执行
    step1 = Step(step_id="step01", task="query_order", order_id="ORD1008")
    step2 = Step(step_id="step02", task="permission_check", order_id="ORD1008")
    llm_responses = [Plan(steps=[step1, step2])]

    agent, llm, env = agent_factory(llm_responses=llm_responses)

    from unittest.mock import Mock
    query_order = env["tools"]["query_order"]
    permission_check = env["tools"]["permission_check"]
    query_order.query_order = Mock(wraps=query_order.query_order)
    permission_check.check_permission = Mock(wraps=permission_check.check_permission)

    state = agent.run("U001", "帮我查一下订单 ORD1008")

    assert state.step_states.get("query_order") == "failed"
    assert state.step_results["query_order"]["success"] == False
    assert agent.manager.plan.steps[0].status == "failed"
    assert agent.manager.plan.steps[1].status == "pending"

    assert query_order.query_order.call_count==1
    assert permission_check.check_permission.call_count==0



def test_03_completed_step_should_not_execute_again(agent_factory):
    """
    验证：已经完成的步骤，在 Agent 恢复执行时不应该重复执行。
    """


    step1 = Step(step_id="step01", task="query_order", status="completed",order_id="ORD1001")
    step2 = Step(step_id="step02", task="permission_check", depends_on=["step01"],order_id="ORD1001")
    llm_responses=[Plan(steps=[step1, step2]),text_response("订单 ORD1001 查询成功，订单已支付199.00")]
    agent, llm, env = agent_factory(llm_responses=llm_responses)

    from unittest.mock import Mock
    query_order = env["tools"]["query_order"]
    permission_check = env["tools"]["permission_check"]
    query_order.query_order = Mock(wraps=query_order.query_order)
    permission_check.check_permission = Mock(wraps=permission_check.check_permission)

    state = agent.run("U001", "帮我查订单 ORD1001")

    assert state.step_states.get("query_order") is None
    assert state.step_states.get("permission_check") == "completed"

    assert state.step_results.get("query_order") is None
    assert state.step_results["permission_check"]["success"] == True
    assert agent.manager.plan.steps[0].status == "completed"
    assert agent.manager.plan.steps[1].status == "completed"

    assert query_order.query_order.call_count==0
    assert permission_check.check_permission.call_count==1



def test_04_timeout_should_retry_and_complete_step(agent_factory):
     """
    验证：
     某个步骤执行失败后，Agent 应该根据失败原因
     决定重试、终止还是重新规划。
      下面验证技术异常发生超时，进行重试，重试后成功
     """

     step1 = Step(step_id="step01", task="query_order", order_id="ORD1001")
     step2 = Step(step_id="step02", task="permission_check", depends_on=["step01"], order_id="ORD1001")

     llm_responses =[Plan(steps=[step1, step2]), text_response("订单ORD1001查询成功")]

     agent, llm, env = agent_factory(llm_responses=llm_responses,order_tool=TimeoutRetryOrderTool(retry=1))


     from unittest.mock import Mock
     query_order = env["tools"]["query_order"]
     permission_check = env["tools"]["permission_check"]
     query_order.query_order = Mock(wraps=query_order.query_order)
     permission_check.check_permission = Mock(wraps=permission_check.check_permission)

     state = agent.run("U001", "帮我查订单 ORD1001")

     assert state.step_states.get("query_order")=="completed"
     assert state.step_states.get("permission_check") == "completed"

     assert agent.manager.plan.steps[0].status == "completed"
     assert agent.manager.plan.steps[1].status == "completed"

     assert query_order.query_order.call_count==2
     assert permission_check.check_permission.call_count==1



def test_05_step_failed_due_to_business_check_and_finish(env):
    # TC05	业务校验失败	是否终止后续退款和通知步骤
    from unittest.mock import Mock
    query_order = env["tools"]["query_order"]
    permission_check = env["tools"]["permission_check"]
    execute_refund = env["tools"]["execute_refund"]

    query_order.query_order = Mock(wraps=query_order.query_order)
    permission_check.check_permission = Mock(wraps=permission_check.check_permission)
    execute_refund.execute_refund = Mock(wraps=execute_refund.execute_refund)

    step1 = Step(step_id="step01", task="query_order",order_id="ORD1001")
    step2 = Step(step_id="step02", task="permission_check", depends_on=["step01"],order_id="ORD1001")
    step3 = Step(step_id="step03", task="execute_refund", depends_on=["step02"], order_id="ORD1001")
    step4 = Step(step_id="step04", task="send_notification", depends_on=["step03"], order_id="ORD1001")

    llm = FakeLLM([Plan(steps=[step1, step2, step3,step4])])
    agent = LLMPlanAgent(llm, env["tools"])
    #U002 没有操作ORD1001的权限
    state = agent.run("U002", "帮我把订单ORD1001退款")

    assert state.step_states.get("query_order")=="completed"
    assert state.step_states.get("permission_check") == "failed"
    assert state.step_results["query_order"]["success"]==True
    assert state.step_results["permission_check"]["success"] == True
    assert state.step_results["permission_check"]["allowed"]==False


    assert agent.manager.plan.steps[0].status == "completed"
    assert agent.manager.plan.steps[1].status == "failed"
    assert agent.manager.plan.steps[2].status == "pending"
    assert agent.manager.plan.steps[3].status == "pending"

    assert query_order.query_order.call_count==1
    assert permission_check.check_permission.call_count==1
    assert execute_refund.execute_refund.call_count==0








