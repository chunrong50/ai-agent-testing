from langchain_core.prompts import ChatPromptTemplate

#
# def prompt():
#     # 7.
#     # 编写带强约束的系统提示词（Prompt Template）
#     def build_prompt(system_prompt=None):
#         system_prompt = (
#             "你是一个严谨的企业助手。\n"
#             "请根据以下检索到的上下文资料来回答用户的问题。\n"
#             "如果你不知道答案，或者资料中没有提及，请直接回答“根据已知信息无法回答”，绝对不允许自行编造。\n\n"
#             "上下文资料:\n{context}"
#         ) if not system_prompt else (f"{system_prompt}""上下文资料：\n{context}")
#
#
#         prompt = ChatPromptTemplate.from_messages([
#             ("system", system_prompt),
#             ("human", "{input}"),
#         ])
#
#         return prompt
#
#     return build_prompt


 # 编写带强约束的系统提示词（Prompt Template）
def build_prompt(system_prompt=None):
    system_prompt = (
        "你是一个严谨的企业助手。\n"
        "请根据以下检索到的上下文资料来回答用户的问题。\n"
        "如果你不知道答案，或者资料中没有提及，请直接回答“根据已知信息无法回答”，绝对不允许自行编造。\n\n"
        "上下文资料:\n{context}"
    ) if not system_prompt else (f"{system_prompt}""上下文资料：\n{context}")


    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    return prompt

