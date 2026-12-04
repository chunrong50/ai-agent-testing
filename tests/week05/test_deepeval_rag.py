
import json
import logging
from pathlib import Path

import pytest
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric
)

from evaluation.llm_judge import LLMJudge

logger = logging.getLogger(__name__)

CASES_PATH = (
    Path(__file__).resolve().parents[2]
    / "tests"
    / "week04"
    / "datasets"
    / "day24_rag_cases.json"
)


# @pytest.mark.smoke
@pytest.mark.real_llm
def test_rag_deepeval_evaluation(
    rag_chain,
    deepeval_judge_model
):
    # 1. 加载原有 RAG 测试数据
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    case = data["test_cases"][1]

    question = case["question"]

    logger.info(f"用户问题{question}")

    # 2. 执行真实 RAG
    response = rag_chain.invoke({
        "input": question
    })

    logger.info(f"AI 回答：{response['answer']}")
    assert response is not None
    assert response["answer"]
    assert response["context"]

    # 3. 构造 DeepEval 测试对象
    test_case = LLMTestCase(
        input=question,
        actual_output=response["answer"],
        retrieval_context=[
            doc.page_content
            for doc in response["context"]
        ]
    )

    # 4. 创建 Faithfulness 指标
    faithfulness = FaithfulnessMetric(
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    # 5. 创建 Answer Relevancy 指标
    relevancy = AnswerRelevancyMetric(
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    # 6. 执行真实评估
    faithfulness.measure(test_case)
    relevancy.measure(test_case)

    # 7. 输出评估结果
    logger.info(
        f"Faithfulness score: {faithfulness.score}"
    )
    logger.info(
        f"Faithfulness reason: {faithfulness.reason}"
    )

    logger.info(
        f"Answer Relevancy score: {relevancy.score}"
    )
    logger.info(
        f"Answer Relevancy reason: {relevancy.reason}"
    )

    # 8. 确保评估正常完成
    assert faithfulness.score is not None
    assert relevancy.score is not None

@pytest.mark.real_llm
def test_rag_deepeval_evaluation_and_llm_judge(rag_chain, deepeval_judge_model,llm_openai):
    # 1. 加载原有 RAG 测试数据
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    case = data["test_cases"][1]

    question = case["question"]

    logger.info(f"用户问题: {question}")

    # 2. 执行真实 RAG
    response = rag_chain.invoke({
        "input": question
    })

    logger.info(f"AI 回答：{response['answer']}")
    assert response is not None
    assert response["answer"]
    assert response["context"]

    # 3. 构造 DeepEval 测试对象
    test_case = LLMTestCase(
        input=question,
        actual_output=response["answer"],
        retrieval_context=[
            doc.page_content
            for doc in response["context"]
        ]
    )

    # 4. 创建 Faithfulness 指标
    faithfulness = FaithfulnessMetric(
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    # 5. 创建 Answer Relevancy 指标
    relevancy = AnswerRelevancyMetric(
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    # 6. 执行真实评估
    faithfulness.measure(test_case)
    relevancy.measure(test_case)

    # 7. 输出评估结果
    logger.info(
        f"Faithfulness score: {faithfulness.score}"
    )
    logger.info(
        f"Faithfulness reason: {faithfulness.reason}"
    )

    logger.info(
        f"Answer Relevancy score: {relevancy.score}"
    )
    logger.info(
        f"Answer Relevancy reason: {relevancy.reason}"
    )

    # 8. 确保评估正常完成
    assert faithfulness.score is not None
    assert relevancy.score is not None

    # 9.  LLM as a judge
    # 获取真实检索内容
    context = "\n".join(doc.page_content for doc in response["context"])

    # 执行Judge
    judge = LLMJudge(llm_openai)


    result = judge.evaluate(question=question, context=context, answer=response["answer"],
                            ground_truth=case["ground_truth"])

    logger.info(f"judge result = {result}")

    assert result is not None
    assert result["passed"] is True

