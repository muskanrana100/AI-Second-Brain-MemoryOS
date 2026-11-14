
from backend.vector_database import (
    sync_knowledge_base,
    semantic_search,
    collection
)

print("\n========== VECTOR DATABASE TEST ==========\n")

print("Syncing your Second Brain data...")

total = sync_knowledge_base()

print("Total records indexed:", total)

print("ChromaDB records:", collection.count())

print("\nTesting semantic search...")

results = semantic_search(
    "What information do I have about my projects?",
    top_k=5
)

for result in results:

    print("\nTitle:", result["metadata"]["title"])
    print("Category:", result["metadata"]["category"])
    print("Distance:", round(result["distance"], 4))
    print("Content:", result["content"][:200])

print("\n========== TEST COMPLETED ==========")
