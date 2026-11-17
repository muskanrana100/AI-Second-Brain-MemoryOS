
from pathlib import Path
from functools import lru_cache

import chromadb

from backend.database import get_items


# ---------------- PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

VECTOR_DB_PATH = BASE_DIR / "database" / "chroma_db"

VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)


# ---------------- CHROMA DATABASE ----------------

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)

collection = client.get_or_create_collection(
    name="second_brain_knowledge",
    metadata={"hnsw:space": "cosine"}
)


# ---------------- EMBEDDING MODEL ----------------

@lru_cache(maxsize=1)
def get_embedding_model():

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

    return model


# ---------------- TEXT PREPARATION ----------------

def prepare_knowledge_item(item, category):

    title = (
        item.get("title")
        or item.get("name")
        or f"{category} item"
    )

    content_parts = []

    for key, value in item.items():

        if key in ["id", "stored_name"]:
            continue

        if value is not None:

            if isinstance(value, (dict, list)):
                value = str(value)

            content_parts.append(
                f"{key}: {value}"
            )

    content = " | ".join(content_parts)

    document = f"{title}. {content}"

    return {
        "id": str(item["id"]),
        "title": str(title),
        "content": document,
        "category": category
    }


# ---------------- SYNC SQLITE TO CHROMA ----------------

def sync_knowledge_base():

    sources = [
        ("memories", "Memory"),
        ("notes", "Note"),
        ("tasks", "Task"),
        ("projects", "Project")
    ]

    model = get_embedding_model()

    total_synced = 0

    for record_type, category in sources:

        items = get_items(record_type)

        prepared_items = [
            prepare_knowledge_item(item, category)
            for item in items
        ]

        # Remove old vector records for this type
        collection.delete(
            where={"record_type": record_type}
        )

        if not prepared_items:
            continue

        documents = [
            item["content"]
            for item in prepared_items
        ]

        embeddings = model.encode(
            documents,
            convert_to_numpy=True
        ).tolist()

        ids = [
            item["id"]
            for item in prepared_items
        ]

        metadatas = [
            {
                "title": item["title"],
                "category": item["category"],
                "record_type": record_type
            }
            for item in prepared_items
        ]

        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        total_synced += len(prepared_items)

    return total_synced


# ---------------- SEMANTIC SEARCH ----------------

def semantic_search(question, top_k=5):

    if collection.count() == 0:
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        [question],
        convert_to_numpy=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count())
    )

    search_results = []

    if not results["ids"]:
        return []

    for index, item_id in enumerate(results["ids"][0]):

        search_results.append({
            "id": item_id,
            "content": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return search_results