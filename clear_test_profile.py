
from backend.database import delete_item

deleted = delete_item(
    "profile",
    "memoryos_user_profile"
)

if deleted:
    print("Test profile cleared successfully!")
else:
    print("No test profile found.")
