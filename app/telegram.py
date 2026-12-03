import logging

import requests

from app.config import settings

log = logging.getLogger(__name__)


def notify_telegram(name: str, phone: str, service: str) -> None:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        log.warning("Telegram not configured, skipping notification")
        return

    text = (
        "🔔 Новая заявка\n"
        f"Имя: {name}\n"
        f"Телефон: {phone}\n"
        f"Услуга: {service}"
    )
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    try:
        requests.post(
            url,
            json={"chat_id": settings.telegram_chat_id, "text": text},
            timeout=5,
        )
    except requests.RequestException as exc:
        log.error("Telegram notify failed: %s", exc)
