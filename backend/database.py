
import sqlite3
import json
import uuid

from pathlib import Path
from datetime import datetime


# -----------------------------------
# DATABASE CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "memoryos.db"


# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# -----------------------------------
# SYNC STATE MANAGEMENT
# -----------------------------------

def create_sync_state_table(connection):

    connection.execute("""
        CREATE TABLE IF NOT EXISTS app_state (

            key TEXT PRIMARY KEY,

            value TEXT NOT NULL
        )
    """)

    connection.execute("""
        INSERT OR IGNORE INTO app_state (key, value)
        VALUES ('knowledge_dirty', '1')
    """)


def mark_knowledge_dirty(connection):

    create_sync_state_table(connection)

    connection.execute("""
        UPDATE app_state
        SET value = '1'
        WHERE key = 'knowledge_dirty'
    """)


def is_knowledge_dirty():

    connection = get_connection()

    create_sync_state_table(connection)

    cursor = connection.execute("""
        SELECT value
        FROM app_state
        WHERE key = 'knowledge_dirty'
    """)

    row = cursor.fetchone()

    connection.commit()
    connection.close()

    return row is None or row["value"] == "1"


def clear_knowledge_dirty():

    connection = get_connection()

    create_sync_state_table(connection)

    connection.execute("""
        UPDATE app_state
        SET value = '0'
        WHERE key = 'knowledge_dirty'
    """)

    connection.commit()
    connection.close()


# -----------------------------------
# INITIALIZE DATABASE
# -----------------------------------

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (

            id TEXT PRIMARY KEY,

            record_type TEXT NOT NULL,

            title TEXT NOT NULL,

            data_json TEXT NOT NULL,

            created_at TEXT,

            updated_at TEXT
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_records_type
        ON records(record_type)
    """)

    create_sync_state_table(connection)

    connection.commit()

    connection.close()


# -----------------------------------
# SAVE RECORD
# -----------------------------------

def save_item(record_type, item):

    item = dict(item)

    item_id = str(item.get("id") or uuid.uuid4())

    item["id"] = item_id

    title = str(
        item.get("title")
        or item.get("name")
        or item_id
    )

    now = datetime.now().isoformat()

    created_at = item.get("created_at", now)

    updated_at = now

    data_json = json.dumps(
        item,
        default=str
    )

    connection = get_connection()

    connection.execute("""
        INSERT OR REPLACE INTO records
        (
            id,
            record_type,
            title,
            data_json,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        item_id,
        record_type,
        title,
        data_json,
        created_at,
        updated_at
    ))

    mark_knowledge_dirty(connection)

    connection.commit()

    connection.close()

    return item_id


# -----------------------------------
# GET RECORDS
# -----------------------------------

def get_items(record_type):

    connection = get_connection()

    cursor = connection.execute("""
        SELECT data_json
        FROM records
        WHERE record_type = ?
        ORDER BY created_at DESC
    """, (record_type,))

    rows = cursor.fetchall()

    connection.close()

    return [
        json.loads(row["data_json"])
        for row in rows
    ]


# -----------------------------------
# UPDATE RECORD
# -----------------------------------

def update_item(record_type, item_id, updated_data):

    connection = get_connection()

    cursor = connection.execute("""
        SELECT data_json
        FROM records
        WHERE id = ? AND record_type = ?
    """, (str(item_id), record_type))

    row = cursor.fetchone()

    if row is None:

        connection.close()

        return False

    item = json.loads(row["data_json"])

    item.update(updated_data)

    item["id"] = str(item_id)

    title = str(
        item.get("title")
        or item.get("name")
        or item_id
    )

    connection.execute("""
        UPDATE records
        SET title = ?,
            data_json = ?,
            updated_at = ?
        WHERE id = ? AND record_type = ?
    """, (
        title,
        json.dumps(item, default=str),
        datetime.now().isoformat(),
        str(item_id),
        record_type
    ))

    mark_knowledge_dirty(connection)

    connection.commit()

    connection.close()

    return True


# -----------------------------------
# DELETE RECORD
# -----------------------------------

def delete_item(record_type, item_id):

    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM records
        WHERE id = ? AND record_type = ?
    """, (str(item_id), record_type))

    deleted = cursor.rowcount > 0

    if deleted:
        mark_knowledge_dirty(connection)

    connection.commit()

    connection.close()

    return deleted


# -----------------------------------
# COUNT RECORDS
# -----------------------------------

def count_items(record_type):

    connection = get_connection()

    cursor = connection.execute("""
        SELECT COUNT(*)
        FROM records
        WHERE record_type = ?
    """, (record_type,))

    count = cursor.fetchone()[0]

    connection.close()

    return count


# -----------------------------------
# PERSONAL PROFILE MANAGEMENT
# -----------------------------------

DEFAULT_PROFILE = {
    "id": "memoryos_user_profile",
    "name": "",
    "learning_preferences": "",
    "interests": "",
    "career_goals": "",
    "response_style": ""
}


def get_user_profile():

    initialize_database()

    profiles = get_items("profile")

    for profile in profiles:

        if profile.get("id") == "memoryos_user_profile":
            return profile

    return DEFAULT_PROFILE.copy()


def save_user_profile(profile_data):

    profile = DEFAULT_PROFILE.copy()

    profile.update(profile_data)

    profile["id"] = "memoryos_user_profile"

    save_item("profile", profile)

    return profile


def update_user_profile(updated_data):

    profile = get_user_profile()

    profile.update(updated_data)

    return save_user_profile(profile)
