import chromadb
import pandas as pd
from chromadb.utils import embedding_functions


def build_index(client=None):
    if client is None:
        client = chromadb.PersistentClient(path="chroma_db")
    ef = embedding_functions.DefaultEmbeddingFunction()

    df = pd.read_csv("data/projects.csv").fillna("")

    try:
        client.delete_collection("projects")
    except Exception:
        pass
    collection = client.create_collection("projects", embedding_function=ef)

    docs, metas, ids = [], [], []
    for i, row in df.iterrows():
        docs.append(
            f"{row['project_name']} in {row['area']}. "
            f"Configurations: {str(row['bhk_options']).replace(';', ', ')} BHK. "
            f"Price: {row['price_min_lakh']} to {row['price_max_lakh']} lakhs. "
            f"Amenities: {str(row['amenities']).replace(';', ', ')}. "
            f"Status: {row['status']}. {row['description']}."
        )
        metas.append({
            "project_name": str(row["project_name"]),
            "area": str(row["area"]),
            "price_min_lakh": float(row["price_min_lakh"]),
            "price_max_lakh": float(row["price_max_lakh"]),
            "status": str(row["status"]),
            "source": str(row["source"]),
        })
        ids.append(f"proj_{i}")

    collection.add(ids=ids, documents=docs, metadatas=metas)
    return len(docs)


if __name__ == "__main__":
    print(f"Stored {build_index()} projects in the vector database")