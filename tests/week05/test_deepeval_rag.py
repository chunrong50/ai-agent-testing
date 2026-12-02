

from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric
)
import logging
logger = logging.getLogger(__name__)

def test_rag_deepeval_evaluation(
    deepeval_judge_model,
    # 这里接入现有真实 RAG fixture
):

    # 1. 执行真实 RAG
    # response = ...
    # retrieved_documents = ...

    # 2. 构造 DeepEval 测试数据
    test_case = LLMTestCase(
        input=question,
        actual_output=response["answer"],
        retrieval_context=[
            doc.page_content
            for doc in retrieved_documents
        ]
    )

    # 3. 创建评估指标
    faithfulness = FaithfulnessMetric(
        threshold=None,
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    relevancy = AnswerRelevancyMetric(
        threshold=None,
        model=deepeval_judge_model,
        include_reason=True,
        async_mode=False
    )

    # 4. 执行评估
    faithfulness.measure(test_case)
    relevancy.measure(test_case)

    # 5. 输出评估结果
    logger.info(
        f"Faithfulness: {faithfulness.score}, "
        f"Reason: {faithfulness.reason}"
    )

    logger.info(
        f"Answer Relevancy: {relevancy.score}, "
        f"Reason: {relevancy.reason}"
    )

    assert faithfulness.score is not None
    assert relevancy.score is not None