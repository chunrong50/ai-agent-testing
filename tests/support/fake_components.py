import copy
from typing import Optional

from tools.order_tool import OrderTool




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

