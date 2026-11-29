import asyncio
import logging
from typing import Optional

from bot.config.settings import EmailRetryConfig
from bot.domain.interfaces import EmailDispatcher, EmailRepository

logger = logging.getLogger(__name__)


class EmailDeliveryService:
    def __init__(
        self,
        email_repository: EmailRepository,
        email_dispatcher: EmailDispatcher,
        config: EmailRetryConfig = EmailRetryConfig(),
    ) -> None:
        self._email_repository = email_repository
        self._email_dispatcher = email_dispatcher
        self._config = config
        self._task: Optional[asyncio.Task] = None

    async def send(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        tg_user_id: Optional[int] = None,
    ) -> bool:
        try:
            await self._email_dispatcher.send_report(
                recipient_email=recipient_email,
                subject=subject,
                body=body,
            )
            await self._email_repository.save_delivery_result(
                tg_user_id=tg_user_id,
                recipient_email=recipient_email,
                subject=subject,
                body=body,
                status="SUCCESS",
            )
            return True
        except Exception as exc:
            logger.exception("Email send failed. Reason: %s", exc)
            await self._email_repository.save_delivery_result(
                tg_user_id=tg_user_id,
                recipient_email=recipient_email,
                subject=subject,
                body=body,
                status="FAILED",
            )
            return False

    async def run_forever(self) -> None:
        logger.info(
            "Email delivery retry worker started (poll=%ss, delay=%ss, pause=%ss)",
            self._config.poll_interval_seconds,
            self._config.per_email_delay_seconds,
            self._config.pause_after_failures_seconds,
        )
        while True:
            try:
                canceled_count = await self._email_repository.cancel_expired_emails(
                    max_age_hours=self._config.max_age_hours
                )
                if canceled_count > 0:
                    logger.info(
                        "Marked %s expired emails (>%sh) as CANCELED",
                        canceled_count,
                        self._config.max_age_hours,
                    )

                pending = await self._email_repository.get_pending_failed_emails(
                    max_age_hours=self._config.max_age_hours
                )
                consecutive_failures = 0

                for email_id, recipient_email, subject, body in pending:
                    try:
                        await self._email_dispatcher.send_report(
                            recipient_email=recipient_email,
                            subject=subject,
                            body=body,
                        )
                        await self._email_repository.mark_sent(email_id)
                        consecutive_failures = 0
                        logger.info("Retry email id=%s to %s succeeded", email_id, recipient_email)
                    except Exception as exc:
                        consecutive_failures += 1
                        await self._email_repository.mark_failed_attempt(email_id)
                        logger.exception("Email send failed. Reason: %s", exc)

                        if consecutive_failures >= self._config.max_failures_before_pause:
                            logger.warning(
                                "Reached %s consecutive retry failures. Pausing worker for %s seconds...",
                                consecutive_failures,
                                self._config.pause_after_failures_seconds,
                            )
                            await asyncio.sleep(self._config.pause_after_failures_seconds)
                            break

                    await asyncio.sleep(self._config.per_email_delay_seconds)

            except asyncio.CancelledError:
                logger.info("Email delivery retry worker stopped")
                raise
            except Exception as exc:
                logger.exception("Unexpected error in email delivery retry worker. Reason: %s", exc)

            await asyncio.sleep(self._config.poll_interval_seconds)

    async def __aenter__(self) -> "EmailDeliveryService":
        if self._config.enabled:
            self._task = asyncio.create_task(self.run_forever())
        else:
            logger.info("Email delivery retry worker is disabled via EMAIL_RETRY_WORKER_ENABLED")
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
