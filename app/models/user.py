from beanie import Document
from typing import Optional
from datetime import datetime
from pydantic import Field


class User(Document):
    """
    Модель пользователя Telegram
    
    Attributes:
        telegram_id (int): Уникальный ID пользователя в Telegram
        username (Optional[str]): Имя пользователя в Telegram (может отсутствовать)
        first_name (Optional[str]): Имя пользователя (может отсутствовать)
        last_name (Optional[str]): Фамилия пользователя (может отсутствовать)
        created_at (datetime): Дата и время регистрации пользователя
        last_active (datetime): Дата и время последней активности пользователя
    """
    telegram_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "users"