from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from datetime import datetime
from app.models.user import User
from app.services.task_service import TaskService
from app.services.user_service import UserService
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = Router()


class TaskStates(StatesGroup):
    """Состояния для машины состояний добавления задачи"""
    choosing_category = State()
    entering_custom_category = State()
    entering_title = State()
    entering_deadline = State()


TASK_CATEGORIES = ["Аналитика", "Разработка", "Тестирование", "Документация"]


@router.message(F.text == "➕ Добавить задачу")
@router.message(F.text.startswith("/add_task"))
async def start_adding_task(message: Message, state: FSMContext):
    """
    Начало процесса добавления задачи - выбор категории
    Отображает клавиатуру с выбором категории задачи
    """
    logger.info(f"User {message.from_user.id} started adding a new task")
    try:
        from app.keyboards.inline import get_category_keyboard
        
        await message.answer(
            "Выберите категорию задачи:",
            reply_markup=get_category_keyboard(TASK_CATEGORIES)
        )
        
        await state.set_state(TaskStates.choosing_category)
        logger.info(f"Category selection sent to user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error starting task creation for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при начале создания задачи. Попробуйте позже.")


@router.message(TaskStates.entering_custom_category)
async def process_custom_category(message: Message, state: FSMContext):
    """
    Обработка ввода пользовательской категории
    Проверяет корректность введенной категории и сохраняет её в состоянии
    """
    logger.info(f"User {message.from_user.id} entered custom category")
    try:
        category = message.text.strip()
        
        # Валидация категории
        if not category:
            await message.answer("Категория не может быть пустой. Пожалуйста, введите название категории:")
            return
        
        if len(category) > 50:
            await message.answer("Название категории слишком длинное (максимум 50 символов). Пожалуйста, введите более короткое название:")
            return
        
        # Сохраняем пользовательскую категорию в состоянии
        await state.update_data(category=category)
        
        await message.answer(f"Вы выбрали категорию: {category}\n\nВведите название задачи:")
        await state.set_state(TaskStates.entering_title)
        logger.info(f"Custom category '{category}' saved for user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error processing custom category for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при обработке категории. Попробуйте позже.")


@router.message(TaskStates.entering_title)
async def process_task_title(message: Message, state: FSMContext):
    """
    Обработка ввода названия задачи
    Проверяет корректность введенного названия и сохраняет его в состоянии
    """
    logger.info(f"User {message.from_user.id} entered task title")
    try:
        title = message.text.strip()
        
        # Валидация названия задачи
        if not title:
            await message.answer("Название задачи не может быть пустым. Пожалуйста, введите название задачи:")
            return
        
        if len(title) > 200:
            await message.answer("Название задачи слишком длинное (максимум 200 символов). Пожалуйста, введите более короткое название:")
            return
        
        # Сохраняем название задачи в состоянии
        await state.update_data(title=title)
        
        await message.answer("Введите дедлайн задачи (в формате ДД.ММ.ГГГГ ЧЧ:ММ):")
        await state.set_state(TaskStates.entering_deadline)
        logger.info(f"Task title '{title}' saved for user {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error processing task title for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при обработке названия задачи. Попробуйте позже.")


@router.message(TaskStates.entering_deadline)
async def process_task_deadline(message: Message, state: FSMContext):
    """
    Обработка ввода дедлайна задачи и создание задачи
    Проверяет корректность введенного дедлайна, создает задачу в базе данных
    и отправляет подтверждение пользователю
    """
    logger.info(f"User {message.from_user.id} entered task deadline")
    try:
        deadline_str = message.text.strip()
        
        # Валидация формата даты
        if not deadline_str:
            await message.answer("Дедлайн не может быть пустым. Пожалуйста, введите дедлайн в формате ДД.ММ.ГГГГ ЧЧ:ММ:")
            return
        
        # Парсим дедлайн из строки
        deadline = datetime.strptime(deadline_str, "%d.%m.%Y %H:%M")
        
        # Проверяем, что дедлайн не в прошлом
        if deadline < datetime.now():
            await message.answer("Дедлайн не может быть в прошлом. Пожалуйста, введите корректную дату:")
            return
        
        # Получаем данные из состояния
        user_data = await state.get_data()
        category = user_data.get("category")
        title = user_data.get("title")
        
        # Получаем или создаем пользователя через UserService
        user = await UserService.get_or_create_user(
            telegram_id=message.from_user.id,
            first_name=message.from_user.first_name or "",
            last_name=message.from_user.last_name,
            username=message.from_user.username
        )
        
        # Создаем задачу
        task = await TaskService.create_task(
            user_id=user.id,
            category=category,
            title=title,
            deadline=deadline
        )
        
        # Отправляем подтверждение
        await message.answer(f"✅ Задача создана!\n\nКатегория: {category}\nНазвание: {title}\nДедлайн: {deadline.strftime('%d.%m.%Y %H:%M')}")
        
        # Сбрасываем состояние
        await state.clear()
        logger.info(f"Task created successfully for user {message.from_user.id} with task id {task.id}")
        
    except ValueError as ve:
        logger.warning(f"Invalid date format from user {message.from_user.id}: {ve}")
        await message.answer("❌ Неверный формат даты. Пожалуйста, введите дедлайн в формате ДД.ММ.ГГГГ ЧЧ:ММ:")
    except Exception as e:
        logger.error(f"Error creating task for user {message.from_user.id}: {e}")
        await message.answer("Произошла ошибка при создании задачи. Попробуйте позже.")
        # Сбрасываем состояние в случае ошибки
        await state.clear()