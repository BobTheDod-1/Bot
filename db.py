# db.py
import sqlite3
from pathlib import Path
from typing import List, Optional
import string

DB_PATH = Path("bot_data.sqlite3")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Пользователи + постоянная буква-ник
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            letter TEXT
        )
        """
    )

    # Ожидание в лобби
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS lobby_waiting (
            user_id INTEGER PRIMARY KEY,
            table_name TEXT,
            joined_at INTEGER
        )
        """
    )

    # Сессии (мини-чаты)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT,
            started_at INTEGER,
            finished_at INTEGER
        )
        """
    )

    # Участники сессий
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS session_participants (
            session_id INTEGER,
            user_id INTEGER,
            PRIMARY KEY (session_id, user_id)
        )
        """
    )

    # Сообщения в сессиях
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS session_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            from_user_id INTEGER,
            to_user_id INTEGER,
            text TEXT,
            sent_at INTEGER
        )
        """
    )

    # Оценки собеседников (анкета 1–10)
    cur.execute(
    """
    CREATE TABLE IF NOT EXISTS survey_ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER,
        from_user_id INTEGER,
        to_user_id INTEGER,
        rating INTEGER,
        answered_at INTEGER,
        human_likelihood INTEGER,
        leadership INTEGER
    )
    """
    )

        # --- моральные отношения (вектор интенсий) ---
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS moral_relations (
            from_virtual_id INTEGER NOT NULL,
            to_virtual_id   INTEGER NOT NULL,
            emotion_name    TEXT    NOT NULL,
            value           REAL    NOT NULL,
            updated_at      INTEGER NOT NULL,
            PRIMARY KEY (from_virtual_id, to_virtual_id, emotion_name)
        )
        """
    )

    # --- инверсии / резкие изменения интенсий (опционально) ---
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS moral_inversions (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            from_virtual_id INTEGER NOT NULL,
            to_virtual_id   INTEGER NOT NULL,
            emotion_name    TEXT    NOT NULL,
            old_value      REAL    NOT NULL,
            new_value      REAL    NOT NULL,
            changed_at     INTEGER NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def get_conn():
    return sqlite3.connect(DB_PATH)


def upsert_user(user_id: int, username: str, first_name: str, last_name: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO users (user_id, username, first_name, last_name, letter)
        VALUES (?, ?, ?, ?, (SELECT letter FROM users WHERE user_id = ?))
        ON CONFLICT(user_id) DO UPDATE SET
            username=excluded.username,
            first_name=excluded.first_name,
            last_name=excluded.last_name
        """,
        (user_id, username, first_name, last_name, user_id),
    )
    conn.commit()
    conn.close()


def add_to_lobby(user_id: int, table_name: str, joined_at: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO lobby_waiting (user_id, table_name, joined_at)
        VALUES (?, ?, ?)
        """,
        (user_id, table_name, joined_at),
    )
    conn.commit()
    conn.close()


def remove_from_lobby(user_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM lobby_waiting WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def remove_many_from_lobby(user_ids: List[int]):
    if not user_ids:
        return
    conn = get_conn()
    cur = conn.cursor()
    cur.executemany(
        "DELETE FROM lobby_waiting WHERE user_id = ?",
        [(uid,) for uid in user_ids],
    )
    conn.commit()
    conn.close()


def get_waiting_for_table(table_name: str, limit: int) -> List[int]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT user_id FROM lobby_waiting
        WHERE table_name = ?
        ORDER BY joined_at ASC
        LIMIT ?
        """,
        (table_name, limit),
    )
    rows = cur.fetchall()
    conn.close()
    return [r[0] for r in rows]


def create_session(table_name: str, started_at: int) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO sessions (table_name, started_at, finished_at)
        VALUES (?, ?, NULL)
        """,
        (table_name, started_at),
    )
    session_id = cur.lastrowid
    conn.commit()
    conn.close()
    return session_id


def add_session_participants(session_id: int, user_ids: List[int]):
    conn = get_conn()
    cur = conn.cursor()
    cur.executemany(
        """
        INSERT INTO session_participants (session_id, user_id)
        VALUES (?, ?)
        """,
        [(session_id, uid) for uid in user_ids],
    )
    conn.commit()
    conn.close()


def finish_session(session_id: int, finished_at: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE sessions SET finished_at = ? WHERE session_id = ?",
        (finished_at, session_id),
    )
    conn.commit()
    conn.close()


def get_session_participants(session_id: int) -> List[int]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id FROM session_participants WHERE session_id = ?",
        (session_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [r[0] for r in rows]


def get_user_name(user_id: int) -> str:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT COALESCE(first_name, ''), COALESCE(last_name, ''), COALESCE(username, '')
        FROM users WHERE user_id = ?
        """,
        (user_id,),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return str(user_id)
    first, last, username = row
    if username:
        return f"@{username}"
    full = (first + " " + last).strip()
    return full or str(user_id)


def log_session_message(
    session_id: int,
    from_user_id: int,
    to_user_id: Optional[int],
    text: str,
    sent_at: int,
):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO session_messages (session_id, from_user_id, to_user_id, text, sent_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (session_id, from_user_id, to_user_id, text, sent_at),
    )
    conn.commit()
    conn.close()


def save_rating(
    session_id: int,
    from_user_id: int,
    to_user_id: int,
    rating: int,
    answered_at: int,
    human_likelihood: int | None = None,
    leadership: int | None = None,
):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO survey_ratings (
            session_id,
            from_user_id,
            to_user_id,
            rating,
            answered_at,
            human_likelihood,
            leadership
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            from_user_id,
            to_user_id,
            rating,
            answered_at,
            human_likelihood,
            leadership,
        ),
    )
    conn.commit()
    conn.close()


# ---- буквы пользователей ----

LETTERS_ALPHABET = string.ascii_uppercase  # A..Z


def get_user_letter(user_id: int) -> Optional[str]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT letter FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row and row[0] else None


def assign_new_letter_if_needed(user_id: int) -> str:
    current = get_user_letter(user_id)
    if current:
        return current

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT letter FROM users WHERE letter IS NOT NULL")
    used_rows = cur.fetchall()
    conn.close()
    used = {r[0] for r in used_rows if r[0]}

    for ch in LETTERS_ALPHABET:
        if ch not in used:
            new_letter = ch
            break
    else:
        idx = 0
        while True:
            first = LETTERS_ALPHABET[idx // len(LETTERS_ALPHABET)]
            second = LETTERS_ALPHABET[idx % len(LETTERS_ALPHABET)]
            candidate = first + second
            if candidate not in used:
                new_letter = candidate
                break
            idx += 1

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET letter = ? WHERE user_id = ?",
        (new_letter, user_id),
    )
    conn.commit()
    conn.close()
    return new_letter


def get_user_letter_or_id(user_id: int) -> str:
    letter = get_user_letter(user_id)
    if letter:
        return letter
    return str(user_id)


def get_letters_by_table_from_users() -> dict[str, list[str]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT lw.table_name, u.letter
        FROM lobby_waiting lw
        JOIN users u ON lw.user_id = u.user_id
        WHERE u.letter IS NOT NULL
        ORDER BY lw.table_name ASC, u.letter ASC
        """
    )
    rows = cur.fetchall()
    conn.close()

    result: dict[str, list[str]] = {}
    for table_name, letter in rows:
        result.setdefault(table_name, []).append(letter)
    return result

# ---- moral relations ----

def load_moral_relation_vector(
    from_virtual_id: int,
    to_virtual_id: int,
    size: int,
) -> np.ndarray:
    import numpy as np
    from emotions.models import EMOTIONS 

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT emotion_name, value
        FROM moral_relations
        WHERE from_virtual_id = ? AND to_virtual_id = ?
        """,
        (from_virtual_id, to_virtual_id),
    )
    rows = cur.fetchall()
    conn.close()

    vec = np.zeros(size, dtype=float)
    idx_map = {e: i for i, e in enumerate(EMOTIONS)}
    for emotion_name, value in rows:
        idx = idx_map.get(emotion_name)
        if idx is not None:
            vec[idx] = float(value)
    return vec


def upsert_moral_relation(
    from_virtual_id: int,
    to_virtual_id: int,
    emotion_name: str,
    value: float,
    updated_at: int,
    old_value: float | None = None,
):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO moral_relations (from_virtual_id, to_virtual_id, emotion_name, value, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(from_virtual_id, to_virtual_id, emotion_name)
        DO UPDATE SET value = excluded.value,
                      updated_at = excluded.updated_at
        """,
        (from_virtual_id, to_virtual_id, emotion_name, value, updated_at),
    )

    # лог инверсий/резких изменений, если нужно
    if old_value is not None and old_value * value < 0:
        cur.execute(
            """
            INSERT INTO moral_inversions
                (from_virtual_id, to_virtual_id, emotion_name, old_value, new_value, changed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (from_virtual_id, to_virtual_id, emotion_name, old_value, value, updated_at),
        )

    conn.commit()
    conn.close()


def delete_moral_relations_for_user(user_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        DELETE FROM moral_relations
        WHERE from_virtual_id = ? OR to_virtual_id = ?
        """,
        (user_id, user_id),
    )
    conn.commit()
    conn.close()
