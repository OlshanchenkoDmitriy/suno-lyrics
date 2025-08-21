import os
from dataclasses import dataclass
from typing import Set

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    token: str
    allowed_users: Set[int]


def load_config() -> Config:
    load_dotenv()
    token = os.getenv("TELEGRAM_TOKEN") or ""
    allowed_raw = (os.getenv("ALLOWED_USERS") or "").strip()
    allowed: Set[int] = set()
    if allowed_raw:
        for part in allowed_raw.split(","):
            part = part.strip()
            if not part:
                continue
            try:
                allowed.add(int(part))
            except ValueError:
                # игнорируем некорректные элементы
                pass
    return Config(token=token, allowed_users=allowed)


def is_allowed(user_id: int, allowed_users: Set[int]) -> bool:
    # Если список пуст — доступ открыт всем; иначе только перечисленным
    return not allowed_users or user_id in allowed_users
"""
Конфигурация приложения
"""

import os
from dataclasses import dataclass
from typing import List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv не обязателен


@dataclass
class Config:
    """Конфигурация бота"""
    token: str
    allowed_users: List[int]


def load_config() -> Config:
    """Загружает конфигурацию из переменных окружения"""
    import logging
    log = logging.getLogger(__name__)

    log.debug("Loading configuration...")

    token = os.getenv("TELEGRAM_TOKEN", "")
    log.debug(f"Token loaded: {'***' if token else 'NOT SET'}")

    # Парсим список разрешенных пользователей
    allowed_users_str = os.getenv("ALLOWED_USERS", "")
    log.debug(f"Allowed users string: '{allowed_users_str}'")

    allowed_users = []

    if allowed_users_str:
        try:
            allowed_users = [
                int(uid.strip()) 
                for uid in allowed_users_str.split(",") 
                if uid.strip().isdigit()
            ]
            log.debug(f"Parsed allowed users: {allowed_users}")
        except ValueError as e:
            log.error(f"Error parsing allowed users: {e}")
            allowed_users = []

    config = Config(
        token=token,
        allowed_users=allowed_users
    )

    log.info(f"Configuration loaded successfully")
    return config


def is_allowed(user_id: int, allowed_users: List[int]) -> bool:
    """Проверяет разрешен ли доступ пользователю"""
    # Если список пустой - доступ открыт всем
    if not allowed_users:
        return True

    return user_id in allowed_users