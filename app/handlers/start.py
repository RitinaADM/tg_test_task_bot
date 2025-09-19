from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from app.keyboards.reply import get_main_menu
from app.utils.logger import get_logger
import logging

logger: logging.Logger = get_logger(__name__)
router: Router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработчик команды /start
    Отправляет приветственное сообщение и отображает главное меню
    """
    logger.info(f"User {message.from_user.id} started the bot")
    try:
        welcome_text = (
            "Добро пожаловать в Task Tracker Bot! 📝\n\n"
            "Я помогу вам управлять вашими задачами и не забывать о дедлайнах.\n\n"
            "Выберите действие из меню ниже:"
        )
        
        await message.answer(
            welcome_text,
            reply_markup=get_main_menu()
        )
        logger.info(f"Welcome message sent to user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error sending welcome message to user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при отправке приветственного сообщения. Попробуйте позже.")


@router.message(F.text == "❓ Помощь")
@router.message(Command("help"))
async def cmd_help(message: Message):
    """
    Обработчик команды /help и кнопки "❓ Помощь"
    Отправляет справочную информацию о возможностях бота
    """
    logger.info(f"User {message.from_user.id} requested help")
    try:
        help_text = (
            "🤖 <b>Task Tracker Bot</b> - помощь\n\n"
            "Доступные команды:\n"
            "/start - Запуск бота\n"
            "/help - Помощь\n"
            "/add_task - Добавить новую задачу\n"
            "/my_tasks - Мои активные задачи\n"
            "/completed - Выполненные задачи\n\n"
            "Вы можете использовать кнопки меню для навигации."
        )
        
        await message.answer(help_text)
        logger.info(f"Help message sent to user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error sending help message to user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при отправке справки. Попробуйте позже.")