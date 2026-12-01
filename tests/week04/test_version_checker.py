
from rag.version_checker import VersionChecker
from tests.week04.support.rag_components import FakeRetriever

documents = [
    {
        "id": "D001",
        "content": "订单支付成功后可以申请退款",
        "version": 1,
        "status": "inactive"
    },
    {
        "id": "D002",
        "content": "订单支付后，用户可以在7天内申请退款",
        "version": 2,
        "status": "active"
    },
    {
        "id": "D003",
        "content": "退款需要经过权限校验",
        "version": 2,
        "status": "active"
    }
]



def test_01_matching_version_is_exact_and_active():
    # Retriever 能否检索到正确文档
    retriever = FakeRetriever(documents, ["D001", "D002", "D003"])
    query = "已支付订单如何申请退款"
    ret_result = retriever.retrieve(query=query)

    doc_map = {doc["id"]: doc for doc in documents}

    ret_docs = [
        doc_map[doc_id]
        for doc_id in ret_result
        if doc_id in doc_map
    ]

    checker=VersionChecker(current_version=2)
    valid_result=checker.validate(ret_docs)


    assert len(valid_result)==2
    assert valid_result[0]["id"]=="D002"
    assert valid_result[1]["id"]=="D003"


