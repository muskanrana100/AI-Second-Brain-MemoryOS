
from backend.memory_extractor import extract_memory_candidates


test_messages = [
    "I prefer beginner-friendly explanations with practical examples. "
    "My long-term career goal is to become an AI engineer.",

    "Can you explain the decision tree algorithm?"
]


for index, message in enumerate(test_messages, start=1):

    print(f"\nTEST {index}")
    print("User message:", message)

    results = extract_memory_candidates(message)

    print("\nExtracted memories:")

    for memory in results:
        print(memory)

    if not results:
        print("No memories extracted.")
