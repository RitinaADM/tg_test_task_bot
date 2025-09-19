from beanie import Document
from typing import Optional
from datetime import datetime
from pydantic import Field
from bson import ObjectId


class Task(Document):
    """
    Модель задачи пользователя
    """
    user_id: ObjectId
    category: str
    title: str
    deadline: datetime
    is_completed: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    class Settings:
        name = "tasks"
    
    # Конфигурация Pydantic для работы с произвольными типами
    model_config = {
        "arbitrary_types_allowed": True,
        "json_encoders": {
            ObjectId: str,
        }
    }