import pytest
from pydantic import BaseModel

import logging
logger = logging.getLogger(__name__)

@pytest.mark.real_llm
def test_qwen_generate(deepeval_judge_model):

    result = deepeval_judge_model.generate(
        "请用一句话解释什么是 RAG"
    )
    logger.info(f"deepeval model answer: {result}")
    assert isinstance(result, str)
    assert len(result) > 0


class SmokeResult(BaseModel):
    verdict: bool
    reason: str

@pytest.mark.real_llm
def test_qwen_structured_output(deepeval_judge_model):

    result = deepeval_judge_model.generate(
        "判断 1 + 1 是否等于 2，并说明理由",
        schema=SmokeResult
    )
    logger.info(f"deepeval model answer: {result}")
    assert isinstance(result, SmokeResult)
    assert result.verdict is True
    assert result.reason