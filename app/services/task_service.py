from app.models.task import Task
from app.models.user import User
from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from app.utils.logger import get_logger

logger = get_logger(__name__)


class TaskService:
    """Сервис для работы с задачами"""
    
    @staticmethod
    async def create_task(user_id: ObjectId, category: str, title: str, deadline: datetime) -> Task:
        """
        Создать новую задачу
        
        Args:
            user_id: ID пользователя
            category: Категория задачи
            title: Название задачи
            deadline: Дедлайн задачи
            
        Returns:
            Task: Созданная задача
        """
        # Валидация входных данных
        if not isinstance(user_id, ObjectId):
            raise ValueError("Некорректный ID пользователя")
        
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Категория должна быть непустой строкой")
        
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Название задачи должно быть непустой строкой")
        
        if not isinstance(deadline, datetime):
            raise ValueError("Дедлайн должен быть объектом datetime")
        
        # Проверяем, что дедлайн не в прошлом
        if deadline < datetime.now():
            raise ValueError("Дедлайн не может быть в прошлом")
        
        # Ограничиваем длину строк
        category = category.strip()[:50]  # Максимум 50 символов
        title = title.strip()[:200]  # Максимум 200 символов
        
        logger.info(f"Creating new task for user_id: {user_id}")
        task = Task(
            user_id=user_id,
            category=category,
            title=title,
            deadline=deadline
        )
        await task.insert()
        logger.info(f"Task created successfully with id: {task.id}")
        return task
    
    @staticmethod
    async def get_user_tasks(user_id: ObjectId, completed: Optional[bool] = False) -> List[Task]:
        """
        Получить задачи пользователя
        
        Args:
            user_id: ID пользователя
            completed: Фильтр по статусу выполнения (None - все, True - выполненные, False - активные)
            
        Returns:
            List[Task]: Список задач
        """
        logger.debug(f"Getting tasks for user_id: {user_id}, completed: {completed}")
        if completed is None:
            # Все задачи пользователя
            tasks = await Task.find(Task.user_id == user_id).to_list()
        else:
            # Задачи с определенным статусом выполнения
            tasks = await Task.find(
                Task.user_id == user_id,
                Task.is_completed == completed
            ).to_list()
            
        logger.info(f"Found {len(tasks)} tasks for user_id: {user_id}")
        return tasks
    
    @staticmethod
    async def complete_task(task_id: ObjectId) -> bool:
        """
        Отметить задачу как выполненную
        
        Args:
            task_id: ID задачи
            
        Returns:
            bool: Успешность операции
        """
        # Валидация входных данных
        if not isinstance(task_id, ObjectId):
            logger.error(f"Invalid task_id type: {type(task_id)}")
            raise ValueError("Некорректный ID задачи")
        
        logger.info(f"Completing task with id: {task_id}")
        task = await Task.get(task_id)
        if task:
            task.is_completed = True
            task.completed_at = datetime.now()
            await task.save()
            logger.info(f"Task completed successfully: {task_id}")
            return True
        logger.warning(f"Task not found for completion: {task_id}")
        return False
    
    @staticmethod
    async def delete_task(task_id: ObjectId) -> bool:
        """
        Удалить задачу
        
        Args:
            task_id: ID задачи
            
        Returns:
            bool: Успешность операции
        """
        # Валидация входных данных
        if not isinstance(task_id, ObjectId):
            logger.error(f"Invalid task_id type: {type(task_id)}")
            raise ValueError("Некорректный ID задачи")
        
        logger.info(f"Deleting task with id: {task_id}")
        task = await Task.get(task_id)
        if task:
            await task.delete()
            logger.info(f"Task deleted successfully: {task_id}")
            return True
        logger.warning(f"Task not found for deletion: {task_id}")
        return False