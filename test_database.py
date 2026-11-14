
from backend.database import (
    initialize_database,
    save_item,
    get_items,
    update_item,
    delete_item,
    count_items
)

# Initialize database
initialize_database()

# Create test record
test_record = {
    "title": "SQLite Testing",
    "content": "Testing database operations.",
    "category": "Study"
}

# 1. SAVE
record_id = save_item("test", test_record)
print("\n1. SAVE: SUCCESS")

# 2. READ
records = get_items("test")
print("2. READ:", records)

# 3. UPDATE
updated = update_item(
    "test",
    record_id,
    {"content": "Database update is working!"}
)

print("3. UPDATE:", updated)

# 4. VERIFY UPDATE
records = get_items("test")
print("Updated content:", records[0]["content"])

# 5. COUNT
print("4. COUNT:", count_items("test"))

# 6. DELETE
deleted = delete_item("test", record_id)
print("5. DELETE:", deleted)

# 7. VERIFY DELETE
print("Remaining test records:", count_items("test"))

print("\nALL DATABASE TESTS COMPLETED!")
