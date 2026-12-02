import pytest
from pathlib import Path
import json

from rag.rag_demo import RAG
from tests.support.prompts import build_prompt

PROMPT_PATH = ( Path(__file__).resolve().parents[2]
                / "prompts"
                / "payment_agent_system.txt"
                )

RULES_PATH = ( Path(__file__).resolve().parents[2]
                / "tests"
                / "week04"
                / "reference"
                / "refund_rules.txt"
                )


@pytest.fixture
def rag_chain(llm_openai):

    rag=RAG(llm_openai)
    # 系统prompt
    system_prompt= PROMPT_PATH.read_text(encoding="utf-8")
    # refund_business_rules
    raw_text=RULES_PATH.read_text(encoding="utf-8")

    # rag chain
    return rag.run_mini_rag(raw_text=raw_text,prompt=build_prompt(system_prompt))