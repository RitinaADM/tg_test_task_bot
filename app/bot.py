import asyncio
from typing import List, Optional
import logging

# Инициализация подключения к базе данных
from app.models.user import User
from app.models.task import Task
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.config import settings
from app.utils.logger import get_logger


async def main() -> None:
    """
    Основная функция запуска бота
    Инициализирует подключение к базе данных и запускает Telegram-бота
    """
    # Преобразуем строковый уровень логирования в числовой
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    # Настраиваем логирование
    logger: logging.Logger = get_logger(__name__, level=log_level)
    logger.info("Starting Task Tracker Bot")
    
    # Инициализируем подключение к MongoDB
    client = AsyncIOMotorClient(settings.mongodb_uri)
    database = client[settings.mongodb_database]
    
    # Инициализируем Beanie
    await init_beanie(database, document_models=[User, Task])
    
    # Импортируем Aiogram только после инициализации базы данных
    from aiogram import Bot, Dispatcher
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    
    # Создаем бота и диспетчер
    if settings.bot_token is None:
        raise ValueError("BOT_TOKEN is not set in environment variables")
    
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Импортируем и регистрируем обработчики
    from app.handlers import router as handlers_router
    
    # Регистрируем обработчики
    dp.include_router(handlers_router)
    
    # Регистрируем команды бота
    from aiogram.types import BotCommand
    
    commands = [
        BotCommand(command="start", description="Start the bot"),
        BotCommand(command="help", description="Help"),
        BotCommand(command="add_task", description="Add a new task"),
        BotCommand(command="my_tasks", description="My tasks"),
        BotCommand(command="completed", description="Completed tasks"),
    ]
    
    await bot.set_my_commands(commands)
    
    # Запускаем бота
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())