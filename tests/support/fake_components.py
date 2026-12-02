import copy
from typing import Optional

from tools.order_tool import OrderTool


from src.exceptions.llm_exceptions import LLMServerError, LLMTimeoutError
from tools.permission_tool import PermissionTool


class FakeModel:
    #  构造一个假模型，避免真实调用 LLM
    def generate(self,question):
        if len(question)<20:
            return "订单支付成功"
        else:
            return "文本过长，请重新开一个窗口"


class TimeoutFakeModel:
    """模拟调用即超时的假模型"""
    def __init__(self, timeout_seconds=30):
        self.timeout_seconds = timeout_seconds

    def generate(self, question):
        # 模拟底层 SDK 超时，例如 requests.Timeout / openai.APITimeoutError
        raise LLMTimeoutError(f"模型接口请求超时（>{self.timeout_seconds}s）")




class NotTextModel:
    def generate(self,question):
        return 12345

class EmptyModel:
    def generate(self,question):
        return ""

class BlankModel:
    def generate(self, question):
        return "   "


class ServerErrorFakeModel:
    #  构造一个假模型，模拟接口返回500
    def generate(self, question):
        raise LLMServerError(status_code=500)


class SpyModel:

    def __init__(self):
        self.received_question = None

    def generate(self, question):
        self.received_question = question
        return "查询完成"

class SpyModel2:

    def __init__(self):
        self.received_question = None

    def generate(self, question):
        #模型适配器收到的内容与用户不一致
        question=str.replace(question,"6","8")
        self.received_question = question
        print(f"模型收到的问题是：{self.received_question}")
        return "查询完成"



class FakeLLM:

    def __init__(self,responses):
        self.responses =list(responses)
        self.calls = []

    def chat(self,message,tools=None):
        self.calls.append({"message":copy.deepcopy(message),"tools":copy.deepcopy(tools)})
        return self.responses.pop(0)





#负责模拟评估过程
class FakeJudge:
    def __init__(self,response):
        self.response =response
        self.calls = []

    def judge(self,business_rule,order_context,agent_response):
        # 返回{
        #     "passed": True,
        #     "score": 1.0,
        #     "reason": "回答符合业务规则"
        # }
        # 记录收到的参数
        self.calls.append({"business_rule":business_rule,"order_context":order_context,"agent_response":agent_response})

        return self.response


class TimeoutOrderTool(OrderTool):

    def query_order(self, order_id):
        raise TimeoutError("db timeout")


class TimeoutRetryOrderTool(OrderTool):
    def __init__(self,orders: Optional[dict] = None,retry=0):
        super().__init__(orders)
        self.retry=retry

    def query_order(self, order_id):
        if self.retry>0:
            self.retry-=1
            raise TimeoutError("db timeout")
        else:
            #重试成功
            order = self.orders.get(order_id.strip())
            return {
                "success": True,
                "data": copy.deepcopy(order)
            }

class DenyPermissionTool(PermissionTool):
    """模拟权限服务判定无权限。"""

    def check_permission(self, user_id, order):
        return {"success": True, "allowed": False, "reason": "无权"}