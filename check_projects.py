from backend.database import (
    initialize_database,
    get_items,
    count_items,
    DATABASE_PATH
)

initialize_database()

print("Database location:", DATABASE_PATH)
print("Projects count:", count_items("projects"))

print("\nSaved Projects:")
for project in get_items("projects"):
    print(project.get("title"))