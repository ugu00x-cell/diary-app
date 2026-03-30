"""
日記データベース操作モジュール
SQLiteを使った日記のCRUD操作を提供する
"""
import sqlite3
import logging
from datetime import datetime
from typing import Optional

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DB_PATH = "diary.db"


def get_connection() -> sqlite3.Connection:
    """DBコネクションを取得する（Row型で結果を返すように設定）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """テーブルを初期化する（存在しなければ作成）"""
    try:
        conn = get_connection()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                mood TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        # 日付で検索しやすいようにインデックス
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_entries_date ON entries(date)
        """)
        conn.commit()
        conn.close()
        logger.info("データベース初期化完了")
    except sqlite3.Error as e:
        logger.error("データベース初期化エラー: %s", e)
        raise


def create_entry(date: str, title: str, content: str, mood: str = "") -> int:
    """日記エントリを作成する

    Args:
        date: 日付（YYYY-MM-DD形式）
        title: タイトル
        content: 本文
        mood: 気分（絵文字など）

    Returns:
        作成されたエントリのID
    """
    try:
        now = datetime.now().isoformat()
        conn = get_connection()
        cursor = conn.execute(
            """INSERT INTO entries (date, title, content, mood, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (date, title, content, mood, now, now)
        )
        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info("日記作成: id=%d, date=%s", entry_id, date)
        return entry_id
    except sqlite3.Error as e:
        logger.error("日記作成エラー: %s", e)
        raise


def get_entry(entry_id: int) -> Optional[dict]:
    """IDを指定して日記エントリを1件取得する"""
    try:
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM entries WHERE id = ?", (entry_id,)
        ).fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    except sqlite3.Error as e:
        logger.error("日記取得エラー: id=%d, %s", entry_id, e)
        raise


def get_entries(limit: int = 50, offset: int = 0) -> list[dict]:
    """日記エントリを新しい順に取得する"""
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM entries ORDER BY date DESC, id DESC LIMIT ? OFFSET ?",
            (limit, offset)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except sqlite3.Error as e:
        logger.error("日記一覧取得エラー: %s", e)
        raise


def search_entries(keyword: str) -> list[dict]:
    """タイトルまたは本文にキーワードを含む日記を検索する"""
    try:
        conn = get_connection()
        query = "SELECT * FROM entries WHERE title LIKE ? OR content LIKE ? ORDER BY date DESC"
        pattern = f"%{keyword}%"
        rows = conn.execute(query, (pattern, pattern)).fetchall()
        conn.close()
        logger.info("検索: keyword='%s', 件数=%d", keyword, len(rows))
        return [dict(r) for r in rows]
    except sqlite3.Error as e:
        logger.error("検索エラー: keyword='%s', %s", keyword, e)
        raise


def update_entry(entry_id: int, date: str, title: str, content: str, mood: str = "") -> bool:
    """日記エントリを更新する

    Returns:
        更新できたらTrue、対象がなければFalse
    """
    try:
        now = datetime.now().isoformat()
        conn = get_connection()
        cursor = conn.execute(
            """UPDATE entries SET date=?, title=?, content=?, mood=?, updated_at=?
               WHERE id=?""",
            (date, title, content, mood, now, entry_id)
        )
        conn.commit()
        updated = cursor.rowcount > 0
        conn.close()
        if updated:
            logger.info("日記更新: id=%d", entry_id)
        else:
            logger.warning("日記更新: id=%d が見つからない", entry_id)
        return updated
    except sqlite3.Error as e:
        logger.error("日記更新エラー: id=%d, %s", entry_id, e)
        raise


def delete_entry(entry_id: int) -> bool:
    """日記エントリを削除する

    Returns:
        削除できたらTrue、対象がなければFalse
    """
    try:
        conn = get_connection()
        cursor = conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        if deleted:
            logger.info("日記削除: id=%d", entry_id)
        else:
            logger.warning("日記削除: id=%d が見つからない", entry_id)
        return deleted
    except sqlite3.Error as e:
        logger.error("日記削除エラー: id=%d, %s", entry_id, e)
        raise
