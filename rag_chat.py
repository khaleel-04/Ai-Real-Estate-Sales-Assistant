import os

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from google import genai

from ingest import build_index

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
llm = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="chroma_db")

try:
    collection = client.get_collection("projects", embedding_function=ef)
except Exception:
    build_index(client)
    collection = client.get_collection("projects", embedding_function=ef)


def retrieve(question, k=3):
    res = collection.query(query_texts=[question], n_results=k)
    return res["documents"][0]


def answer(question):
    context = "\n".join(f"- {d}" for d in retrieve(question))
    prompt = f"""You are a helpful real estate sales assistant.
Answer ONLY using the project details below. If the answer is not in them,
say you don't have that information and offer to connect the buyer with the
sales team. Never invent prices or availability. Keep the answer short and friendly.

Project details:
{context}

Buyer question: {question}"""
    response = llm.models.generate_content(model=MODEL, contents=prompt)
    return response.text


if __name__ == "__main__":
    while True:
        q = input("\nYou: ")
        if q.strip().lower() == "quit":
            break
        print("\nAssistant:", answer(q))