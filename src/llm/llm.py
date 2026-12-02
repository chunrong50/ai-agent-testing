from typing import Optional, Protocol, Any
import os
from dataclasses import dataclass, field
from openai import OpenAI



# ---------------------------------------------------------------------------
# 与模型供应商解耦的数据结构
# （注意：src/llm_client.py 里已有 LLMClient 类，这里叫 ToolCallingLLM 避免重名）
# ---------------------------------------------------------------------------
@dataclass
class ToolCall:
    id: str
    name: str
    arguments: str  # LLM 返回的是 JSON 字符串，需要 Agent 自己解析


@dataclass
class LLMResponse:
    # LLM 的响应，包含可选的文本内容 content 和工具调用列表 tool_calls
    content: Optional[str] = None
    tool_calls: list[ToolCall] = field(default_factory=list)


class ToolCallingLLM(Protocol):
    # 理解为可以进行工具调用的LLM
    def chat(self, messages: list[dict], tools: Optional[list[dict]] = None) -> LLMResponse: ... # ... Protocol协议的占位



from dotenv import load_dotenv
load_dotenv()

class OpenAICompatibleLLM:
    """真实模型适配器（OpenAI 兼容接口：OpenAI / DeepSeek / 通义千问等），仅 Smoke Test 使用。
    环境变量：LLM_API_KEY（必需）、LLM_BASE_URL、LLM_MODEL
    """

    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None,
                 base_url: Optional[str] = None):

        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"), # 使用的是qianwen AI
                             base_url=base_url or os.getenv("OPENAI_BASE_URL"))
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def chat(self, messages: list[dict], tools: Optional[list[dict]] = None) -> LLMResponse:
        kwargs: dict[str, Any] = {"model": self.model, "messages": messages, "temperature": 0}
        if tools:
            kwargs["tools"] = tools
        msg = self.client.chat.completions.create(**kwargs).choices[0].message
        calls = [ToolCall(id=tc.id, name=tc.function.name, arguments=tc.function.arguments or "{}")
                 for tc in (msg.tool_calls or [])]
        return LLMResponse(content=msg.content, tool_calls=calls)
