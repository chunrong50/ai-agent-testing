from langchain_core.prompts import ChatPromptTemplate

DEFAULT_SYSTEM_HEADER = (
    "你是一个严谨的企业助手。\n"
    "请根据以下检索到的上下文资料来回答用户的问题。\n"
    "如果你不知道答案，或者资料中没有提及，请直接回答“根据已知信息无法回答”，绝对不允许自行编造。"
)


 # 编写带强约束的系统提示词（Prompt Template）
def build_prompt(system_prompt:str|None=None):
    header=system_prompt.strip() if system_prompt and system_prompt.strip() else DEFAULT_SYSTEM_HEADER

    if "{context}" not in header:
        full_system_prompt = f"{header}\n\n上下文资料：\n{{context}}"
    else:
        full_system_prompt = header

    return ChatPromptTemplate.from_messages([
        ("system", full_system_prompt),
        ("human", "{input}"),
    ])



