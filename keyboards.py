from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='📢 Опубликовать сообщение', callback_data='pub:start')],
        [InlineKeyboardButton(text='📡 Мои каналы и группы', callback_data='dest:list')],
        [InlineKeyboardButton(text='⚡ Графики света', callback_data='power:info')],
        [InlineKeyboardButton(text='📊 Статистика', callback_data='stats')],
        [InlineKeyboardButton(text='🩺 Состояние системы', callback_data='health')],
    ])


def destination_keyboard(rows) -> InlineKeyboardMarkup:
    buttons = [[InlineKeyboardButton(text=f"{r['title']} ({r['chat_id']})", callback_data=f"pub:to:{r['chat_id']}")] for r in rows]
    buttons.append([InlineKeyboardButton(text='Отмена', callback_data='pub:cancel')])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
