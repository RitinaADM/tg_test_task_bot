from aiogram import Router

# Импортируем все роутеры
from .start import router as start_router
from .add_task import router as add_task_router
from .list_tasks import router as list_tasks_router
from .callback import router as callback_router

# Создаем главный роутер и включаем в него все остальные
router = Router()
router.include_router(start_router)
router.include_router(add_task_router)
router.include_router(list_tasks_router)
router.include_router(callback_router)