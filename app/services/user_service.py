from app.models.user import User
from datetime import datetime
from typing import Optional
from app.utils.logger import get_logger

logger = get_logger(__name__)


class UserService:
    """Сервис для работы с пользователями Telegram"""
    
    @staticmethod
    async def get_or_create_user(telegram_id: int, first_name: str, 
                                last_name: Optional[str] = None, 
                                username: Optional[str] = None) -> User:
        """
        Получить пользователя по telegram_id или создать нового
        
        Args:
            telegram_id: ID пользователя в Telegram
            first_name: Имя пользователя
            last_name: Фамилия пользователя (опционально)
            username: Username пользователя (опционально)
            
        Returns:
            User: Объект пользователя
            
        Raises:
            ValueError: Если переданы некорректные данные
        """
        # Валидация входных данных
        if not isinstance(telegram_id, int) or telegram_id <= 0:
            raise ValueError("Некорректный ID пользователя Telegram")
        
        if not isinstance(first_name, str):
            raise ValueError("Имя пользователя должно быть строкой")
        
        if last_name is not None and not isinstance(last_name, str):
            raise ValueError("Фамилия пользователя должна быть строкой или None")
        
        if username is not None and not isinstance(username, str):
            raise ValueError("Username должен быть строкой или None")
        
        # Ограничиваем длину строк
        first_name = first_name[:50]  # Максимум 50 символов
        if last_name:
            last_name = last_name[:50]
        if username:
            username = username[:32]  # Максимум 32 символа для username в Telegram
        
        logger.info(f"Getting or creating user with telegram_id: {telegram_id}")
        user = await User.find_one(User.telegram_id == telegram_id)
        
        if not user:
            logger.info(f"Creating new user with telegram_id: {telegram_id}")
            user = User(
                telegram_id=telegram_id,
                first_name=first_name,
                last_name=last_name,
                username=username
            )
            await user.insert()
        else:
            # Обновляем информацию о последней активности
            logger.debug(f"Updating last active time for user: {telegram_id}")
            user.last_active = datetime.now()
            await user.save()
            
        logger.info(f"User processed successfully: {telegram_id}")
        return user
    
    @staticmethod
    async def update_user_activity(telegram_id: int) -> None:
        """
        Обновить время последней активности пользователя
        
        Args:
            telegram_id: ID пользователя в Telegram
        """
        logger.debug(f"Updating user activity for telegram_id: {telegram_id}")
        user = await User.find_one(User.telegram_id == telegram_id)
        if user:
            user.last_active = datetime.now()
            await user.save()
            logger.debug(f"User activity updated for: {telegram_id}")
        else:
            logger.warning(f"User not found for activity update: {telegram_id}")