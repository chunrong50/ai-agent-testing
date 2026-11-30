from copy import deepcopy




class VersionChecker:

    def __init__(self, current_version=2):
        self.current_version = current_version


    def validate(self, documents):

        if not documents:
            return []

        docs=list()

        for doc in documents:
            if doc["version"]==self.current_version and doc["status"]=="active":
                docs.append(doc)

        return docs

