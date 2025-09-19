from typing import List
from app.models.task import Task


from aiogram import Router, F
from aiogram.types import Message
from app.models.user import User
from app.services.task_service import TaskService
from app.services.user_service import UserService
from app.keyboards.inline import get_task_actions_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = Router()


@router.message(F.text == "📋 Мои задачи")
@router.message(F.text.startswith("/my_tasks"))
async def list_active_tasks(message: Message):
    """
    Отображение активных задач пользователя
    Получает список активных задач пользователя и отправляет их с кнопками действий
    """
    logger.info(f"User {message.from_user.id} requested active tasks list")
    try:
        # Получаем пользователя через UserService
        user: User = await UserService.get_or_create_user(
            telegram_id=message.from_user.id,
            first_name=message.from_user.first_name or "",
            last_name=message.from_user.last_name,
            username=message.from_user.username
        )
        
        # Получаем активные задачи пользователя
        tasks: List[Task] = await TaskService.get_user_tasks(user.id, completed=False)
        
        if not tasks:
            await message.answer("У вас пока нет активных задач.")
            logger.info(f"No active tasks found for user {message.from_user.id}")
            return
        
        # Отправляем каждую задачу отдельным сообщением с кнопками действий
        await message.answer("📋 Ваши активные задачи:")
        
        for i, task in enumerate(tasks, 1):
            task_text = f"<b>{i}. {task.title}</b>\n"
            task_text += f"   Категория: {task.category}\n"
            task_text += f"   Дедлайн: {task.deadline.strftime('%d.%m.%Y %H:%M')}\n"
            
            await message.answer(
                task_text, 
                reply_markup=get_task_actions_keyboard(str(task.id))
            )
        logger.info(f"Sent {len(tasks)} active tasks to user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error listing active tasks for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при получении списка активных задач. Попробуйте позже.")


@router.message(F.text == "✅ Выполненные")
@router.message(F.text.startswith("/completed"))
async def list_completed_tasks(message: Message):
    """
    Отображение выполненных задач пользователя
    Получает список выполненных задач пользователя и отправляет их в виде списка
    """
    logger.info(f"User {message.from_user.id} requested completed tasks list")
    try:
        # Получаем пользователя через UserService
        user: User = await UserService.get_or_create_user(
            telegram_id=message.from_user.id,
            first_name=message.from_user.first_name or "",
            last_name=message.from_user.last_name,
            username=message.from_user.username
        )
        
        # Получаем выполненные задачи пользователя
        tasks: List[Task] = await TaskService.get_user_tasks(user.id, completed=True)
        
        if not tasks:
            await message.answer("У вас пока нет выполненных задач.")
            logger.info(f"No completed tasks found for user {message.from_user.id}")
            return
        
        # Отправляем сообщение с заголовком
        await message.answer("✅ Ваши выполненные задачи:")
        
        # Отправляем каждую задачу отдельным сообщением
        for i, task in enumerate(tasks, 1):
            task_text = f"<b>{i}. {task.title}</b>\n"
            task_text += f"   Категория: {task.category}\n"
            task_text += f"   Дедлайн: {task.deadline.strftime('%d.%m.%Y %H:%M')}\n"
            if task.completed_at:
                task_text += f"   Выполнена: {task.completed_at.strftime('%d.%m.%Y %H:%M')}\n"
            
            await message.answer(task_text)
        logger.info(f"Sent {len(tasks)} completed tasks to user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error listing completed tasks for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при получении списка выполненных задач. Попробуйте позже.")