import sqlite3
import json
from datetime import datetime
import config


class DatabaseManager:
    """работа с sqlite для хранения диалогов"""

    def __init__(self):
        self.db_path = config.database_path
        self._init_db()

    def _init_db(self):
        """создаёт таблицу если её нет"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS conversations
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          name TEXT,
                          created_at TIMESTAMP,
                          messages TEXT)''')

    def save_conversation(self, conversation_id, name, messages):
        """сохраняет или обновляет диалог"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            messages_json = json.dumps(messages, ensure_ascii=False)

            if conversation_id:
                c.execute("UPDATE conversations SET messages = ? WHERE id = ?",
                          (messages_json, conversation_id))
            else:
                c.execute("INSERT INTO conversations (name, created_at, messages) VALUES (?, ?, ?)",
                          (name, datetime.now(), messages_json))
                conversation_id = c.lastrowid

        return conversation_id

    def load_conversation(self, conversation_id):
        """загружает диалог по id"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("SELECT name, messages FROM conversations WHERE id = ?",
                      (conversation_id,))
            result = c.fetchone()

        if result:
            return {"name": result[0], "messages": json.loads(result[1])}
        return None

    def get_all_conversations(self):
        """возвращает список всех диалогов"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("SELECT id, name, created_at FROM conversations ORDER BY created_at DESC")
            conversations = [{"id": row[0], "name": row[1], "created_at": row[2]}
                             for row in c.fetchall()]
        return conversations

    def delete_conversation(self, conversation_id):
        """удаляет диалог"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))

    def rename_conversation(self, conversation_id, new_name):
        """переименовывает диалог"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("UPDATE conversations SET name = ? WHERE id = ?",
                      (new_name, conversation_id))