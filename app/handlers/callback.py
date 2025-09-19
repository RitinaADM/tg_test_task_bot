from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from app.handlers.add_task import TaskStates
from app.services.task_service import TaskService
from bson import ObjectId
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = Router()


@router.callback_query(F.data.startswith("category_"))
async def process_category_selection(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора категории задачи
    Сохраняет выбранную категорию в состоянии и запрашивает название задачи
    """
    logger.info(f"User {callback.from_user.id} selected category")
    try:
        category = callback.data.split("_", 1)[1]
        
        # Сохраняем выбранную категорию в состоянии
        await state.update_data(category=category)
        
        if category == "other":
            await callback.message.edit_text("Введите название новой категории:")
            await state.set_state(TaskStates.entering_custom_category)
        else:
            await callback.message.edit_text(f"Вы выбрали категорию: {category}\n\nВведите название задачи:")
            await state.set_state(TaskStates.entering_title)
        logger.info(f"Category '{category}' processed for user {callback.from_user.id}")
    except Exception as e:
        logger.error(f"Error processing category selection for user {callback.from_user.id}: {e}")
        await callback.answer("Произошла ошибка при обработке категории. Попробуйте позже.")


@router.callback_query(F.data.startswith("complete_"))
async def process_task_completion(callback: CallbackQuery):
    """
    Обработка отметки задачи как выполненной
    Обновляет статус задачи в базе данных и уведомляет пользователя
    """
    task_id = None
    logger.info(f"User {callback.from_user.id} requested task completion")
    try:
        task_id = callback.data.split("_", 1)[1]
        
        # Проверяем формат ID задачи
        if not task_id:
            await callback.answer("Некорректный ID задачи!")
            return
        
        # Преобразуем строковый ID в ObjectId
        object_id = ObjectId(task_id)
        
        # Отмечаем задачу как выполненную
        success = await TaskService.complete_task(object_id)
        
        if success:
            await callback.answer("Задача отмечена как выполненная!")
            # Обновляем текст сообщения, чтобы показать, что задача выполнена
            await callback.message.edit_text(
                callback.message.text + "\n\n✅ Задача выполнена!",
                reply_markup=None
            )
            logger.info(f"Task {task_id} completed for user {callback.from_user.id}")
        else:
            await callback.answer("Ошибка при выполнении задачи!")
            logger.warning(f"Task {task_id} not found for completion by user {callback.from_user.id}")
    except Exception as e:
        logger.error(f"Error completing task {task_id} for user {callback.from_user.id}: {e}")
        await callback.answer("Ошибка при выполнении задачи!")


@router.callback_query(F.data.startswith("delete_"))
async def process_task_deletion(callback: CallbackQuery):
    """
    Обработка удаления задачи
    Удаляет задачу из базы данных и удаляет сообщение с задачей
    """
    task_id = None
    logger.info(f"User {callback.from_user.id} requested task deletion")
    try:
        task_id = callback.data.split("_", 1)[1]
        
        # Проверяем формат ID задачи
        if not task_id:
            await callback.answer("Некорректный ID задачи!")
            return
        
        # Преобразуем строковый ID в ObjectId
        object_id = ObjectId(task_id)
        
        # Удаляем задачу
        success = await TaskService.delete_task(object_id)
        
        if success:
            await callback.answer("Задача удалена!")
            # Удаляем сообщение с задачей
            await callback.message.delete()
            logger.info(f"Task {task_id} deleted for user {callback.from_user.id}")
        else:
            await callback.answer("Ошибка при удалении задачи!")
            logger.warning(f"Task {task_id} not found for deletion by user {callback.from_user.id}")
    except Exception as e:
        logger.error(f"Error deleting task {task_id} for user {callback.from_user.id}: {e}")
        await callback.answer("Ошибка при удалении задачи!")