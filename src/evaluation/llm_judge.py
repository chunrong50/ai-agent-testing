

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from evaluation.prompts import EVALUATION_PROMPT
from evaluation.schemas import JudgeResult
from tests.week04.test_retrieval import ground_truth


class LLMJudge:
    """基于大语言模型的评估器（LLM-as-a-Judge），用于对问答结果进行多维度打分。"""

    def __init__(self,llm):
        # 注入已初始化的 LangChain 聊天/文本模型实例
        self.llm = llm
        # 根据 JudgeResult（Pydantic 模型）创建输出解析器，用于约束输出格式并解析为结构化对象
        self.parser=PydanticOutputParser(pydantic_object=JudgeResult)


    def evaluate(self,question,context,answer,ground_truth):
        """
                评估单条问答对的质量。
                参数:
                    question: 用户提问
                    context: 检索到的参考上下文资料
                    answer: 待评估的模型回答
                返回:
                    包含各维度详情、加权总分与是否通过的字典
        """
        # 1. 从评估模板字符串构造 PromptTemplate
        prompt=PromptTemplate.from_template(EVALUATION_PROMPT)
        # 2. 填充业务变量与 JSON/结构化输出格式说明（format_instructions）
        formatted_prompt=prompt.format(question=question,
                                       context=context,
                                       answer=answer,
                                       ground_truth=ground_truth,
                                       format_instructions=self.parser.get_format_instructions())

        # 3. 调用大模型进行评审
        response = self.llm.invoke(formatted_prompt)

        # 4. 兼容不同返回类型：ChatModel 通常返回 AIMessage（含 .content），部分接口直接返回字符串
        content=response.content if hasattr(response,'content') else response

        # 5. 将模型输出的文本解析为 JudgeResult 实例；若输出不符合格式会抛出 OutputParserException

        result=self.parser.parse(content)


        # 6. 按权重计算加权总分：忠实度 40%、正确性 40%、相关性 20%
        total_score=(result.faithfulness.score*0.4 + result.correctness.score*0.4 + result.relevance.score*0.2)

        # 7. 判定是否通过：加权总分 >= 4.0，且忠实度、正确性单项均不低于 3 分（一票否决/底线门槛）
        passed=(total_score>=4.0 and result.faithfulness.score>=3 and result.correctness.score>=3)

        # 8. 将 Pydantic 子模型转为普通字典后统一返回，便于序列化或入库
        return {
            "faithfulness":result.faithfulness.model_dump(),
            "correctness":result.correctness.model_dump(),
            "relevance":result.relevance.model_dump(),
            "total_score":total_score,
            "passed":passed
        }
