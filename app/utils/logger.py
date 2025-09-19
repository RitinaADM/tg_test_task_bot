import logging
import os
from typing import Optional, Union
from app.config import settings

# Константы для уровней логирования
LOG_LEVEL_DEBUG = logging.DEBUG
LOG_LEVEL_INFO = logging.INFO
LOG_LEVEL_WARNING = logging.WARNING
LOG_LEVEL_ERROR = logging.ERROR
LOG_LEVEL_CRITICAL = logging.CRITICAL


def get_logger(name: str, level: Optional[Union[int, str]] = None) -> logging.Logger:
    """
    Создание и настройка логгера для приложения
    
    Args:
        name: Имя логгера (обычно __name__ модуля)
        level: Уровень логирования (по умолчанию INFO или из переменной окружения LOG_LEVEL)
        
    Returns:
        logging.Logger: Настроенный логгер
        
    Example:
        logger = get_logger(__name__)
        logger.info("Сообщение для логирования")
    """
    # Определяем уровень логирования
    if level is None:
        level_str = settings.log_level.upper()
        level = getattr(logging, level_str, logging.INFO)
    elif isinstance(level, str):
        level = getattr(logging, level.upper(), logging.INFO)
    
    # Создаем логгер
    logger = logging.getLogger(name)
    logger.setLevel(level if level is not None else logging.INFO)
    
    # Если у логгера уже есть обработчики, не добавляем новые
    if not logger.handlers:
        # Создаем форматтер
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Создаем обработчик для вывода в консоль
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level if level is not None else logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Добавляем обработчик к логгеру
        logger.addHandler(console_handler)
    
    return logger