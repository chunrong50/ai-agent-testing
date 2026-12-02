
from deepeval.models import DeepEvalBaseLLM


class QwenDeepEvalModel(DeepEvalBaseLLM):

    def __init__(self, llm):
        self.llm = llm

    def load_model(self):
        return self.llm

    def get_model_name(self):
        return "Qwen-DeepEval-Judge"

    def generate(self, prompt: str, schema=None):
        model = self.load_model()

        if schema is None:
            return model.invoke(prompt).content

        structured_model = model.with_structured_output(schema)
        result = structured_model.invoke(prompt)

        if isinstance(result, schema):
            return result

        return schema(**result)

    async def a_generate(self, prompt: str, schema=None):
        model = self.load_model()

        if schema is None:
            result = await model.ainvoke(prompt)
            return result.content

        structured_model = model.with_structured_output(schema)
        result = await structured_model.ainvoke(prompt)

        if isinstance(result, schema):
            return result

        return schema(**result)
