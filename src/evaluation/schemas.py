


from pydantic import BaseModel, Field


class DimensionScore(BaseModel):
    score: int = Field(ge=0, le=5)
    reason: str


class JudgeResult(BaseModel):
    faithfulness: DimensionScore
    correctness: DimensionScore
    relevance: DimensionScore
