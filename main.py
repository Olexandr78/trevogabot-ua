import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from config import settings
from db import init_db, connect
from keyboards import main_menu, destination_keyboard

logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO), format='%(asctime)s %(levelname)s %(name)s: %(message)s')
log = logging.getLogger('trivogabot')

class PublishFlow(StatesGroup):
    waiting_text = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids

async def cmd_start(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer('ТривогаBot UA працює. Адміністративні функції доступні лише авторизованим адміністраторам.')
        return
    await message.answer('🚨 ТривогаBot UA\nПанель адміністратора', reply_markup=main_menu())

async def cmd_status(message: Message):
    await message.answer('ℹ️ Статус джерел буде показано лише після налаштування та перевірки API. Невідомий статус не означає відбій.')

async def cb_publish_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer('Недостатньо прав', show_alert=True); return
    async with await connect() as db:
        cur = await db.execute('SELECT chat_id,title FROM destinations WHERE enabled=1 ORDER BY title')
        rows = await cur.fetchall()
    if not rows:
        await callback.message.answer('Спочатку додайте бота до каналу/групи як адміністратора, а потім зареєструйте призначення командою /addchat.')
    else:
        await callback.message.answer('Оберіть канал або групу:', reply_markup=destination_keyboard(rows))
    await callback.answer()

async def cb_publish_to(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer('Недостатньо прав', show_alert=True); return
    chat_id = int(callback.data.split(':')[-1])
    await state.update_data(chat_id=chat_id)
    await state.set_state(PublishFlow.waiting_text)
    await callback.message.answer('✏️ Надішліть текст повідомлення. Для скасування напишіть /cancel.')
    await callback.answer()

async def receive_publish_text(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        await state.clear(); return
    data = await state.get_data()
    chat_id = data.get('chat_id')
    if not chat_id:
        await state.clear(); await message.answer('Сесію публікації втрачено. Почніть знову через /start.'); return
    try:
        sent = await bot.send_message(chat_id, message.text or '', parse_mode='HTML', disable_web_page_preview=False)
        async with await connect() as db:
            await db.execute('INSERT INTO publications(admin_id,chat_id,message_id,kind,body) VALUES(?,?,?,?,?)', (message.from_user.id, chat_id, sent.message_id, 'manual', message.text or ''))
            await db.commit()
        await message.answer('✅ Повідомлення опубліковано від імені ТривогаBot UA.')
    except Exception as exc:
        log.exception('Manual publication failed')
        await message.answer(f'Не вдалося опублікувати. Перевірте права бота та ID призначення. Деталі записані в журнал: {type(exc).__name__}.')
    await state.clear()

async def cmd_addchat(message: Message, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    parts = (message.text or '').split(maxsplit=1)
    if len(parts) != 2:
        await message.answer('Використання: /addchat <chat_id>'); return
    try:
        chat_id = int(parts[1])
        chat = await bot.get_chat(chat_id)
        me = await bot.get_me()
        member = await bot.get_chat_member(chat_id, me.id)
        if member.status not in ('administrator', 'creator'):
            await message.answer('Спочатку надайте боту права адміністратора в цьому каналі або групі.'); return
        async with await connect() as db:
            await db.execute('INSERT OR REPLACE INTO destinations(chat_id,title,chat_type,enabled) VALUES(?,?,?,1)', (chat_id, chat.title or str(chat_id), chat.type))
            await db.commit()
        await message.answer(f'✅ Додано: {chat.title or chat_id}')
    except Exception as exc:
        await message.answer(f'Не вдалося додати призначення: {type(exc).__name__}. Перевірте chat_id і права бота.')

async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear(); await message.answer('Публікацію скасовано.')

async def cb_misc(callback: CallbackQuery):
    if callback.data == 'pub:cancel':
        await callback.message.answer('Скасовано.')
    elif callback.data == 'dest:list':
        async with await connect() as db:
            cur = await db.execute('SELECT title,chat_id FROM destinations WHERE enabled=1 ORDER BY title')
            rows = await cur.fetchall()
        await callback.message.answer('📡 Підключені призначення:\n' + ('\n'.join(f'• {r["title"]} — {r["chat_id"]}' for r in rows) if rows else 'Поки немає.'))
    elif callback.data == 'power:info':
        await callback.message.answer('⚡ Графіки ДТЕК 3.2 та 5.1: інтеграцію буде активовано після підключення перевіреного джерела. Бот не публікує вигадані або застарілі графіки.')
    elif callback.data == 'stats':
        async with await connect() as db:
            cur = await db.execute('SELECT COUNT(*) FROM publications')
            count = (await cur.fetchone())[0]
        await callback.message.answer(f'📊 Усього публікацій: {count}')
    elif callback.data == 'health':
        await callback.message.answer('🩺 Бот запущений. Стан зовнішніх джерел: не налаштовано або не перевірено.')
    await callback.answer()

async def main():
    if not settings.bot_token:
        raise RuntimeError('BOT_TOKEN is missing. Copy .env.example to .env and set BOT_TOKEN.')
    await init_db()
    bot = Bot(settings.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.register(cmd_start, CommandStart())
    dp.message.register(cmd_status, Command('status'))
    dp.message.register(cmd_addchat, Command('addchat'))
    dp.message.register(cmd_cancel, Command('cancel'))
    dp.message.register(receive_publish_text, PublishFlow.waiting_text)
    dp.callback_query.register(cb_publish_start, lambda c: c.data == 'pub:start')
    dp.callback_query.register(cb_publish_to, lambda c: c.data.startswith('pub:to:'))
    dp.callback_query.register(cb_misc)
    log.info('ТривогаBot UA started')
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())
