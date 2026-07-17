import sqlite3
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class SQLiteStore:
    def __init__(self, db_path: str = "./research.db"):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS topics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    keywords TEXT NOT NULL,
                    schedule TEXT DEFAULT 'daily',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_id INTEGER REFERENCES topics(id),
                    title TEXT NOT NULL,
                    url TEXT,
                    source TEXT,
                    authors TEXT,
                    abstract TEXT,
                    full_text TEXT,
                    summary TEXT,
                    published TEXT,
                    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(url, topic_id)
                );
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_id INTEGER REFERENCES topics(id),
                    content TEXT NOT NULL,
                    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS search_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_id INTEGER REFERENCES topics(id),
                    queries TEXT,
                    results_count INTEGER,
                    errors TEXT,
                    ran_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def save_article(self, topic_name: str, article: Dict) -> int:
        with self._get_conn() as conn:
            topic = conn.execute("SELECT id FROM topics WHERE name = ?", (topic_name,)).fetchone()
            if not topic:
                conn.execute("INSERT INTO topics (name, keywords) VALUES (?, ?)",
                             (topic_name, json.dumps([])))
                topic_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            else:
                topic_id = topic["id"]
            conn.execute("""
                INSERT OR IGNORE INTO articles
                (topic_id, title, url, source, authors, abstract, full_text, summary, published)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                topic_id,
                article.get("title", ""),
                article.get("url", ""),
                article.get("source", ""),
                json.dumps(article.get("authors", [])),
                article.get("abstract", ""),
                article.get("full_text", ""),
                article.get("summary", ""),
                article.get("published", ""),
            ))
            return conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    def get_articles(self, topic_name: str, limit: int = 20) -> List[Dict]:
        with self._get_conn() as conn:
            rows = conn.execute("""
                SELECT a.* FROM articles a
                JOIN topics t ON a.topic_id = t.id
                WHERE t.name = ?
                ORDER BY a.discovered_at DESC LIMIT ?
            """, (topic_name, limit)).fetchall()
            return [dict(r) for r in rows]

    def log_search(self, topic_name: str, queries: List[str], count: int, errors: List[str]):
        with self._get_conn() as conn:
            topic = conn.execute("SELECT id FROM topics WHERE name = ?", (topic_name,)).fetchone()
            if topic:
                conn.execute("""
                    INSERT INTO search_log (topic_id, queries, results_count, errors)
                    VALUES (?, ?, ?, ?)
                """, (topic["id"], json.dumps(queries), count, json.dumps(errors)))
