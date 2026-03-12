# session_manager.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
import time

from config import SESSION_DURATION


@dataclass
class SessionInfo:
    session_id: int
    table_name: str
    participants: List[int]
    started_at: int
    finishes_at: int
    finished: bool = False


class SessionManager:
    def __init__(self):
        self.sessions: Dict[int, SessionInfo] = {}
        self.user_to_session: Dict[int, int] = {}

    def create_session(self, session_id: int, table_name: str, users: List[int]) -> SessionInfo:
        now = int(time.time())
        info = SessionInfo(
            session_id=session_id,
            table_name=table_name,
            participants=list(users),
            started_at=now,
            finishes_at=now + SESSION_DURATION,
            finished=False,
        )
        self.sessions[session_id] = info
        for uid in users:
            self.user_to_session[uid] = session_id
        return info

    def get_session_by_user(self, user_id: int) -> Optional[SessionInfo]:
        sid = self.user_to_session.get(user_id)
        if sid is None:
            return None
        return self.sessions.get(sid)

    def mark_finished(self, session_id: int):
        info = self.sessions.get(session_id)
        if not info:
            return
        info.finished = True
        for uid in info.participants:
            self.user_to_session.pop(uid, None)

    def is_finished(self, session_id: int) -> bool:
        info = self.sessions.get(session_id)
        if not info:
            return True
        return info.finished or int(time.time()) >= info.finishes_at
