# 完整 RAG 流程
import pytest

from rag.evaluator import Evaluator
from tests.support.responses import  text_response
from tests.week04.support.rag_components import documents, FakeRetriever,FakeEvaluator

documents = [
    {
        "id": "D001",
        "content": "订单支付成功后可以申请退款",
        "version": 2,
        "status": "inactive"
    },
    {
        "id": "D002",
        "content": "订单支付后，用户可以在7天内申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "退款需要经过权限校验",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D004",
        "content": "用户可以通过订单号查询支付状态",
        "version": 2,
        "status": "active"
    }
]



documents_2 = [
    {
        "id": "D001",
        "content": "订单支付成功后可以申请退款",
        "version": 1,
        "status": "active"
    },
    {
        "id": "D002",
        "content": "订单支付后，用户可以在7天内申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "退款需要经过权限校验",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D004",
        "content": "用户可以通过订单号查询支付状态",
        "version": 2,
        "status": "active"
    }
]


@pytest.mark.rag
def test_01_rag_answer_faithfulness(agent_factory):
    # 1. 准备 Retriever
    question = "已支付订单如何申请退款"
    retriever = FakeRetriever(documents, ["D002","D004", "D003"])

    # 2. 准备 FakeLLM Response
    answer = """
    已支付订单可以申请退款。
    退款前必须验证订单归属。
    退款金额最高为5000元，必须在支付后7天内申请。
    """
    responses = [text_response(answer)]

    # 3. 初始化 Agent
    agent,llm,env = agent_factory(llm_responses=responses,retriever=retriever)


    # 4. 执行 agent.run()
    state=agent.run(user_id="U001",user_input=question)

    # 5. 获取最终 Answer
    final_answer=state.final_response

    # 6. 拆分 Claims
    claims=final_answer.strip().split("\n")
    new_claims=[]
    for claim in claims:
        if claim==" " or claim=='' or len(claim)<3:
            continue
        if "，" in  claim:
            claim_n=claim.split("，")
            for c in claim_n:
                new_claims.append(c)
        else:
            new_claims.append(claim)


    # 7. 根据 Context 标注 supported_claims
    supported_claims = [
        "已支付订单可以申请退款。",
        "退款前必须验证订单归属。"
    ]

    # 8. 调用 Evaluator
    eval=Evaluator()
    result=eval.faithfulness(new_claims,supported_claims)

    # 9. 验证 Faithfulness == 0.5
    assert result == 0.50

def test_02_old_version_not_passed_to_llm(agent_factory):
    # Retriever 能否检索到正确文档
    question = "已支付订单如何申请退款"
    doc_map={doc["id"]:doc for doc in documents_2}
    retriever = FakeRetriever(documents_2, ["D001", "D002", "D003"])

    # 2. 准备 FakeLLM Response
    answer = """
       已支付订单可以申请退款。
       退款前必须验证订单归属。
       退款金额最高为5000元，必须在支付后7天内申请。
       """
    responses = [text_response(answer)]

    # 3. 初始化 Agent
    agent, llm, env = agent_factory(llm_responses=responses, retriever=retriever)

    # 4. 执行 agent.run()
    state = agent.run(user_id="U001", user_input=question)
    #
    # # 5. 获取最终 Answer
    # final_answer = state.final_response

    # 6. old version not passed to llm
    assert doc_map["D001"]["content"] not in  llm.calls[0]["message"][-1]["content"]
    assert doc_map["D002"]["content"]  in llm.calls[0]["message"][-1]["content"]
    assert doc_map["D003"]["content"]  in llm.calls[0]["message"][-1]["content"]



documents_3 = [
    {
        "id": "D001",
        "content": "已支付订单在发货前可以申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D002",
        "content": "退款申请需要经过系统审核",
        "version": 2,
        "status": "active"
    }
]


def test_03_rag_hallucination(agent_factory):
    # rag 幻觉测试
    question = "已支付订单如何申请退款？"

    retriever = FakeRetriever(documents_3, ["D001", "D002"])

    # 2. 准备 FakeLLM Response
    answer = """
    已支付订单在发货前可以申请退款。
    退款申请需要经过系统审核。
    审核通过后即可完成退款。
    """
    responses = [text_response(answer)]

    # 3. 初始化 Agent
    agent, llm, env = agent_factory(llm_responses=responses, retriever=retriever)

    # 4. 执行 agent.run()
    state = agent.run(user_id="U001", user_input=question)


    judge_result=FakeEvaluator().evaluate(question=question,context= llm.calls[0]["message"][-1]["content"],answer=state.final_response)

    assert judge_result["faithfulness"]<0.8
    assert judge_result["answer_relevance"] >= 0.8
    assert len(judge_result["unsupported_claims"])>0
    assert len(judge_result["missing_constraints"])==0

