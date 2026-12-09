from src.vectorstore.faiss_store import FAISSVectorStore

print("Class:", FAISSVectorStore)
print("Save method:", hasattr(FAISSVectorStore, "save"))
print("Load method:", hasattr(FAISSVectorStore, "load"))

store = FAISSVectorStore(3)

print("Instance save:", hasattr(store, "save"))