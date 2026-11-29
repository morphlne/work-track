from datetime import datetime, timedelta, timezone
from typing import Optional

from bot.infrastructure.database.sqlite_connection import SQLiteConnectionManager


class SQLiteEmailRepository:
    def __init__(self, connection_manager: SQLiteConnectionManager) -> None:
        self._connection_manager = connection_manager

    async def initialize(self) -> None:
        async with self._connection_manager.connect() as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tg_user_id INTEGER,
                    recipient_email TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    body TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_attempt_at TEXT NOT NULL
                )
                """
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_emails_status_created ON emails (status, created_at)"
            )
            await db.commit()

    async def save_delivery_result(
        self,
        tg_user_id: Optional[int],
        recipient_email: str,
        subject: str,
        body: str,
        status: str,
    ) -> int:
        now_iso = datetime.now(timezone.utc).isoformat()
        clean_email = recipient_email.strip()
        clean_subject = subject.strip()

        async with self._connection_manager.connect() as db:
            if status == "FAILED":
                if tg_user_id is not None:
                    cursor = await db.execute(
                        """
                        SELECT id FROM emails
                        WHERE tg_user_id = ? AND subject = ? AND status = 'FAILED'
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                        (tg_user_id, clean_subject),
                    )
                else:
                    cursor = await db.execute(
                        """
                        SELECT id FROM emails
                        WHERE tg_user_id IS NULL AND recipient_email = ? AND subject = ? AND status = 'FAILED'
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                        (clean_email, clean_subject),
                    )
                existing = await cursor.fetchone()

                if existing is not None:
                    (email_id,) = existing
                    await db.execute(
                        """
                        UPDATE emails
                        SET recipient_email = ?, body = ?, status = 'FAILED', last_attempt_at = ?
                        WHERE id = ?
                        """,
                        (clean_email, body, now_iso, email_id),
                    )
                    await db.commit()
                    return email_id

            cursor = await db.execute(
                """
                INSERT INTO emails (tg_user_id, recipient_email, subject, body, status, created_at, last_attempt_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (tg_user_id, clean_email, clean_subject, body, status, now_iso, now_iso),
            )
            await db.commit()
            return cursor.lastrowid or 0

    async def cancel_expired_emails(self, max_age_hours: int = 48) -> int:
        cutoff_iso = (datetime.now(timezone.utc) - timedelta(hours=max_age_hours)).isoformat()
        async with self._connection_manager.connect() as db:
            cursor = await db.execute(
                """
                UPDATE emails
                SET status = 'CANCELED'
                WHERE status = 'FAILED' AND created_at < ?
                """,
                (cutoff_iso,),
            )
            await db.commit()
            return cursor.rowcount or 0

    async def get_pending_failed_emails(
        self,
        max_age_hours: int = 48,
        limit: int = 20,
    ) -> list[tuple[int, str, str, str]]:
        cutoff_iso = (datetime.now(timezone.utc) - timedelta(hours=max_age_hours)).isoformat()
        async with self._connection_manager.connect() as db:
            cursor = await db.execute(
                """
                SELECT id, recipient_email, subject, body
                FROM emails
                WHERE status = 'FAILED' AND created_at >= ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (cutoff_iso, limit),
            )
            rows = await cursor.fetchall()
        return [(row[0], row[1], row[2], row[3]) for row in rows]

    async def mark_sent(self, email_id: int) -> None:
        now_iso = datetime.now(timezone.utc).isoformat()
        async with self._connection_manager.connect() as db:
            await db.execute(
                "UPDATE emails SET status = 'SUCCESS', last_attempt_at = ? WHERE id = ?",
                (now_iso, email_id),
            )
            await db.commit()

    async def mark_failed_attempt(self, email_id: int) -> None:
        now_iso = datetime.now(timezone.utc).isoformat()
        async with self._connection_manager.connect() as db:
            await db.execute(
                "UPDATE emails SET last_attempt_at = ? WHERE id = ?",
                (now_iso, email_id),
            )
            await db.commit()
