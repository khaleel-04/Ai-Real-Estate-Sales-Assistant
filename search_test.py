import chromadb
from chromadb.utils import embedding_functions

ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection("projects", embedding_function=ef)

while True:
    q = input("\nAsk about a project (or type 'quit'): ")
    if q.strip().lower() == "quit":
        break
    result = collection.query(query_texts=[q], n_results=3)
    for doc, meta in zip(result["documents"][0], result["metadatas"][0]):
        print("\n-", meta["project_name"], "|", meta["area"])
        print("  ", doc)