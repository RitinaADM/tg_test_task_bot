from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_category_keyboard(categories: list) -> InlineKeyboardMarkup:
    """
    Создание inline-клавиатуры с категориями задач
    """
    buttons = []
    
    # Добавляем кнопки для каждой категории
    for category in categories:
        buttons.append([
            InlineKeyboardButton(
                text=category,
                callback_data=f"category_{category}"
            )
        ])
    
    # Добавляем кнопку "Другое"
    buttons.append([
        InlineKeyboardButton(
            text="Другое",
            callback_data="category_other"
        )
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_task_actions_keyboard(task_id: str) -> InlineKeyboardMarkup:
    """
    Создание inline-клавиатуры с действиями над задачей
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="✅ Выполнено",
                callback_data=f"complete_{task_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌ Удалить",
                callback_data=f"delete_{task_id}"
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)