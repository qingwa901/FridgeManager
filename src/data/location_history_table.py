from __future__ import annotations

import sqlite3
from datetime import datetime

from common_lib import Base


class LocationHistoryTable(Base):
    """location_history 表：输入过的每个位置（如"冷藏上层""药箱"）。删除食材时不删这里，添加时用来建议位置。"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self) -> None:
        exists = self.conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='location_history'").fetchone()
        if exists:
            return
        self.conn.execute(
            """
            CREATE TABLE location_history (
                name      TEXT PRIMARY KEY,
                use_count INTEGER NOT NULL DEFAULT 1,
                last_used TEXT NOT NULL
            )
            """
        )
        # 第一次建表：把食材里已经填过的位置先记进去
        cur = self.conn.execute(
            """
            INSERT INTO location_history (name, use_count, last_used)
            SELECT location, COUNT(*), MAX(added_date) FROM foods WHERE location != '' GROUP BY location
            """
        )
        self.get_logger().info("数据库升级：新增位置记录表，已从现有食材导入 %d 条", cur.rowcount)

    def record(self, name: str) -> None:
        """记一次：新位置就新增；已有的次数加一。"""
        self.conn.execute(
            """
            INSERT INTO location_history (name, use_count, last_used) VALUES (?, 1, ?)
            ON CONFLICT(name) DO UPDATE SET use_count=use_count + 1, last_used=excluded.last_used
            """,
            (name, datetime.now().isoformat(timespec="seconds")))

    def list_all(self) -> list[dict]:
        """最近用过的在前。"""
        rows = self.conn.execute(
            "SELECT * FROM location_history ORDER BY last_used DESC, use_count DESC").fetchall()
        return [dict(r) for r in rows]

    def delete(self, name: str) -> bool:
        return self.conn.execute("DELETE FROM location_history WHERE name=?", (name,)).rowcount > 0
