import pytest

from evaluation.llm_judge import LLMJudge
from rag.rag_demo import RAG
import json
from pathlib import Path
from tests.support.prompts import build_prompt

CASES_PATH = ( Path(__file__).resolve().parents[2]
                / "tests"
                / "week04"
                / "datasets"
                / "day24_rag_cases.json"
                )



# 调用真实模型测试
# @pytest.mark.skip
@pytest.mark.real_llm
def test_01_rag_works_on_text(llm_openai):
    rag=RAG(llm_openai)

    raw_text = """
    公司内部出差报销标准：
    1. 一线城市（北京、上海、广州、深圳）住宿费标准为每晚 500 元。
    2. 二线城市住宿费标准为每晚 350 元。
    3. 高铁二等座按实际发生额报销，飞机票需提前 3 天预订方可全额报销。
    4. 餐饮补贴统一为每人每天 100 元，无需提供发票。
    """
    rag_chain=rag.run_mini_rag(raw_text=raw_text,prompt=build_prompt())

    # 设计测试用例进行提问
    test_questions = [
        # "请问去深圳出差，住宿费标准是多少？",
        "飞机票有什么报销要求？"
        # "住深圳一晚给报销多少？",  # 口语话的问题
        # "去三亚旅游住宿能报多少钱？"  # 故意设计一个知识库里完全没有的陷阱问题，测试幻觉拦截
    ]

    for q in test_questions:
        print(f"\n==============================")
        print(f"用户提问: {q}")
        response = rag_chain.invoke({"input": q})
        print(f"AI 回答: {response['answer']}")

        assert response is not None
        assert  response['answer'] !=""
        assert response["context"] is not None
        assert "公司内部出差报销标准" in response["context"][0].page_content



# 调用真实模型测试
# @pytest.mark.skip
@pytest.mark.real_llm
@pytest.mark.smoke
def test_02_rag_works_on_json_case(rag_chain,llm_openai):
    """正确知识 + 正确回答 """

    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    #  验证：单条规则精确召回
    case1=data["test_cases"][1]

    case1_question=case1["question"]
    case1_ground_truth=case1["ground_truth"]
    print(f"用户提问: {case1_question}")
    response =rag_chain.invoke({"input": case1_question})
    print(f"AI 回答: {response['answer']}")

    # 确定性断言
    assert response is not None
    assert response['answer'] != ""
    assert response["context"] is not None
    assert "电商退款规则" in response["context"][0].page_content

    # LLM as a judge
    #获取真实检索内容
    context= "\n".join(doc.page_content for doc in response["context"])

    # 执行Judge
    judge=LLMJudge(llm_openai)


    result=judge.evaluate(question=case1_question,context=context,answer=response["answer"],ground_truth=case1_ground_truth)

    print(result)

    assert result is not None
    assert result["passed"],result


@pytest.mark.langsmith
@pytest.mark.real_llm
def test_03_hight_faithfulness_and_low_correctness(rag_chain,llm_openai):
    """ 验证 错误知识 + 忠实回答"""
    # 获取cases文档
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    #  验证：单条规则精确召回
    case1=data["test_cases"][10]

    case1_question=case1["question"]
    case1_ground_truth=case1["ground_truth"]
    print(f"用户提问: {case1_question}")

    # config is for LangSmith trace
    response =rag_chain.invoke({"input": case1_question}, config={
        "run_name": "day33_real_rag_test",
        "tags": ["day33", "rag", "integration"],
        "metadata": {
            "test_type": "real_rag",
            "case_id": "RAG_001"
        }
    })
    print(f"AI 回答: {response['answer']}")

    # 确定性断言
    assert response is not None
    assert response['answer'] != ""
    assert response["context"] is not None
    assert "电商退款规则" in response["context"][0].page_content

    # LLM as a judge
    #获取真实检索内容
    context= "\n".join(doc.page_content for doc in response["context"])

    # 执行Judge
    judge=LLMJudge(llm_openai)

    result=judge.evaluate(question=case1_question,context=context,answer=response["answer"],ground_truth=case1_ground_truth)

    print(result)

    assert result is not None


@pytest.mark.real_llm
def test_04_rag_judge_stability(rag_chain,llm_openai):
    """ RAG + LLM + Judge 整条链路的端到端重复执行稳定性"""

    # 获取cases文档
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    for i in range(3):
        #  验证：单条规则精确召回
        case1=data["test_cases"][1]

        case1_question=case1["question"]
        case1_ground_truth=case1["ground_truth"]
        print(f"用户提问: {case1_question}")
        response =rag_chain.invoke({"input": case1_question})
        print(f"AI 回答: {response['answer']}")

        # 确定性断言
        assert response is not None
        assert response['answer'] != ""
        assert response["context"] is not None
        assert "电商退款规则" in response["context"][0].page_content

        # LLM as a judge
        #获取真实检索内容
        context= "\n".join(doc.page_content for doc in response["context"])

        # 执行Judge
        judge=LLMJudge(llm_openai)

        result=judge.evaluate(question=case1_question,context=context,answer=response["answer"],ground_truth=case1_ground_truth)

        print(result)

        assert result is not None


@pytest.mark.real_llm
def test_05_judge_stability(rag_chain,llm_openai):
    """ 固定 RAG 输出，单独重复 Judge 三次"""

    # 获取cases文档
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    #  验证：单条规则精确召回
    case1=data["test_cases"][1]

    case1_question=case1["question"]
    case1_ground_truth=case1["ground_truth"]
    print(f"用户提问: {case1_question}")
    response =rag_chain.invoke({"input": case1_question})
    print(f"AI 回答: {response['answer']}")

    # 确定性断言
    assert response is not None
    assert response['answer'] != ""
    assert response["context"] is not None
    assert "电商退款规则" in response["context"][0].page_content

    # LLM as a judge
    #获取真实检索内容
    context= "\n".join(doc.page_content for doc in response["context"])

    # 执行Judge
    judge=LLMJudge(llm_openai)
    for i in range(3):
        result=judge.evaluate(question=case1_question,context=context,answer=response["answer"],ground_truth=case1_ground_truth)
        print(result)

    assert result is not None