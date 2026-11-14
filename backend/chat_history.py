
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime


# -----------------------------------
# DATABASE CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database" / "memoryos.db"


# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

def get_chat_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# -----------------------------------
# INITIALIZE CHAT DATABASE
# -----------------------------------

def initialize_chat_history():

    connection = get_chat_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (

            id TEXT PRIMARY KEY,

            title TEXT NOT NULL,

            created_at TEXT NOT NULL,

            updated_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (

            id TEXT PRIMARY KEY,

            conversation_id TEXT NOT NULL,

            role TEXT NOT NULL,

            content TEXT NOT NULL,

            created_at TEXT NOT NULL,

            FOREIGN KEY (conversation_id)
            REFERENCES conversations(id)
            ON DELETE CASCADE
        )
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_chat_conversation
        ON chat_messages(conversation_id)
    """)

    connection.commit()

    connection.close()


# -----------------------------------
# CREATE CONVERSATION
# -----------------------------------

def create_conversation(title="New Conversation"):

    conversation_id = str(uuid.uuid4())

    now = datetime.now().isoformat()

    connection = get_chat_connection()

    connection.execute("""
        INSERT INTO conversations
        (id, title, created_at, updated_at)
        VALUES (?, ?, ?, ?)
    """, (
        conversation_id,
        title,
        now,
        now
    ))

    connection.commit()

    connection.close()

    return conversation_id


# -----------------------------------
# GET ALL CONVERSATIONS
# -----------------------------------

def get_conversations():

    connection = get_chat_connection()

    cursor = connection.execute("""
        SELECT *
        FROM conversations
        ORDER BY updated_at DESC
    """)

    conversations = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return conversations


# -----------------------------------
# SAVE CHAT MESSAGE
# -----------------------------------

def save_message(conversation_id, role, content):

    message_id = str(uuid.uuid4())

    now = datetime.now().isoformat()

    connection = get_chat_connection()

    connection.execute("""
        INSERT INTO chat_messages
        (id, conversation_id, role, content, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        message_id,
        conversation_id,
        role,
        content,
        now
    ))

    connection.execute("""
        UPDATE conversations
        SET updated_at = ?
        WHERE id = ?
    """, (
        now,
        conversation_id
    ))

    connection.commit()

    connection.close()

    return message_id


# -----------------------------------
# GET CONVERSATION MESSAGES
# -----------------------------------

def get_messages(conversation_id):

    connection = get_chat_connection()

    cursor = connection.execute("""
        SELECT *
        FROM chat_messages
        WHERE conversation_id = ?
        ORDER BY created_at ASC
    """, (conversation_id,))

    messages = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return messages


# -----------------------------------
# UPDATE CONVERSATION TITLE
# -----------------------------------

def update_conversation_title(conversation_id, title):

    connection = get_chat_connection()

    cursor = connection.execute("""
        UPDATE conversations
        SET title = ?, updated_at = ?
        WHERE id = ?
    """, (
        title,
        datetime.now().isoformat(),
        conversation_id
    ))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


# -----------------------------------
# DELETE CONVERSATION
# -----------------------------------

def delete_conversation(conversation_id):

    connection = get_chat_connection()

    cursor = connection.execute("""
        DELETE FROM conversations
        WHERE id = ?
    """, (conversation_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted
