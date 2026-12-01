
documents_old = {
    "D001": "订单未发货前可以申请取消订单",
    "D002": "订单支付成功后，符合条件可以申请退款",
    "D003": "申请退款需要验证用户是否具有订单操作权限",
    "D004": "用户可以通过订单号查询支付状态",
}


documents = [
    {
        "id": "D001",
        "content": "订单未发货前可以申请取消订单",
        "version": 2,
        "status": "active",
    },
    {
        "id": "D002",
        "content": "订单支付成功后，符合条件可以申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "申请退款需要验证用户是否具有订单操作权限",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D004",
        "content": "用户可以通过订单号查询支付状态",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D005",
        "content": "用户可以通过订单号查询支付状态",
        "version": 2,
        "status": "active"
    }
]


document1 = [
    {
        "id": "D001",
        "content": "订单未发货前可以申请取消订单",
        "version": 2,
        "status": "active",
    },
    {
        "id": "D002",
        "content": "订单支付成功后，符合条件可以申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "申请退款需要验证用户是否具有订单操作权限",
        "version": 2,
        "status": "active"
    }
]

document2 = [
    {
        "id": "D001",
        "content": "订单未发货前可以申请取消订单",
        "version": 2,
        "status": "active",
    },
    {
        "id": "D002",
        "content": "订单支付成功后，符合条件可以申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "申请退款需要验证用户是否具有订单操作权限",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D004",
        "content": "用户可以通过订单号查询支付状态",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D005",
        "content": "用户可以通过订单号查询退款状态",
        "version": 2,
        "status": "active"
    }
]

class FakeStorage:
    def __init__(self,documents,version):
        self.docs = documents
        self.version = version

    def get_version(self):
        return self.version

    def update_version(self, new_version):
        self.version=new_version
        return self.version


class FakeVectorDB:
    def __init__(self, documents, version):
        self.docs = documents
        self.version = version

    def get_version(self):
        return self.version

    def update_version(self, new_version):
        self.version=new_version
        return self.version


# fake RAG检索工具
class FakeRetriever:
    def __init__(self,documents,args,version=1):
        self.docs = documents
        self.results = list(args)
        self.version = version

    def add(self, doc_id, text):
        self.docs.append({"id": doc_id, "content": text, "version": self.version})

    def update(self, doc_id, text):
        doc_map={doc["id"]:doc for doc in self.docs}
        if doc_id not in doc_map:
            raise KeyError(doc_id)

        for doc in self.docs:
            if doc["id"] == doc_id:
                doc["content"] = text

    def delete(self, doc_id):
        doc_map = {doc["id"]: doc for doc in self.docs}
        if doc_id not in doc_map:
            raise KeyError(doc_id)

        for i in range(len(self.docs)-1,-1,-1):
            if self.docs[i]["id"] == doc_id:
                self.docs.pop(i)



    def retrieve(self,query,top_k=3):
        return self.results[:top_k]


class FakeReranker:
    def __init__(self,retrieve_result,args):
        self.retrieve_result = retrieve_result
        self.results = list(args)


    def rerank(self, query, top_k=3):
        return self.results[:top_k]



class FakeEvaluator:


    def evaluate(self, question, context, answer):

        return {
            "faithfulness": 0.6,
            "answer_relevance": 0.95,
            "unsupported_claims": [
                "审核通过后即可完成退款"
            ],
            "missing_constraints": []
        }

