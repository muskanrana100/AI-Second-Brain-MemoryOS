from backend.database import (
    initialize_database,
    get_items,
    count_items,
    DATABASE_PATH
)

initialize_database()

print("\n========== DATABASE CHECK ==========")

print("Database location:", DATABASE_PATH)

print("\nNotes count:", count_items("notes"))
print("Tasks count:", count_items("tasks"))

print("\n========== SAVED TASKS ==========")

tasks = get_items("tasks")

for task in tasks:
    print(task.get("title"), "|", task.get("completed"))

print("\n====================================")