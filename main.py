import asyncio
import json
import logging
import os
from pathlib import Path
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from db import init_db, connect
from keyboards import main_menu, destination_keyboard
from services.alerts import AlertSourceError, fetch_odessa_snapshot

logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO), format='%(asctime)s %(levelname)s %(name)s: %(message)s')
log = logging.getLogger('trivogabot')


class PublishFlow(StatesGroup):
    waiting_text = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


def load_persisted_alert_state():
    try:
        return json.loads(Path(settings.alert_state_path).read_text(encoding='utf-8'))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None


def save_persisted_alert_state(snapshot) -> None:
    path = Path(settings.alert_state_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        'state': snapshot.state_key,
        'source_time': snapshot.source_timestamp.isoformat(),
        'updated_at': datetime.now(timezone.utc).isoformat(),
    }
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    os.replace(temporary, path)


async def cmd_start(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer('ТривогаBot UA працює. Адміністративні функції доступні лише авторизованим адміністраторам.')
        return
    await message.answer('🚨 ТривогаBot UA\nПанель адміністратора', reply_markup=main_menu())


async def cmd_status(message: Message):
    async with await connect() as db:
        cur = await db.execute("SELECT state, source_time, updated_at FROM source_state WHERE source_key='alerts:odesa'")
        row = await cur.fetchone()
    if row:
        state, source_time, updated_at = row
    else:
        saved = load_persisted_alert_state()
        if not saved:
            await message.answer('ℹ️ Статус Одеської області ще не отримано. Невідомий стан не означає відбій.')
            return
        state = saved.get('state', '')
        source_time = saved.get('source_time')
        updated_at = saved.get('updated_at', 'невідомо')
    label = 'активні повідомлення про тривогу' if state.startswith('active:') else 'активних повідомлень про тривогу не знайдено'
    await message.answer(
        f'ℹ️ Одеська область: {label}.\n'
        f'Масштаб: {state.split(":")[1]}.\n'
        f'Остання перевірка: {updated_at} UTC.\n'
        f'Час джерела: {source_time or "не вказано"}.\n'
        'Це не статус конкретно міста Південне. Для безпеки орієнтуйтеся на офіційні сповіщення.'
    )


async def cb_publish_start(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer('Недостатньо прав', show_alert=True)
        return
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
        await callback.answer('Недостатньо прав', show_alert=True)
        return
    chat_id = int(callback.data.split(':')[-1])
    await state.update_data(chat_id=chat_id)
    await state.set_state(PublishFlow.waiting_text)
    await callback.message.answer('✏️ Надішліть текст повідомлення. Для скасування напишіть /cancel.')
    await callback.answer()


async def receive_publish_text(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        await state.clear()
        return
    data = await state.get_data()
    chat_id = data.get('chat_id')
    if not chat_id:
        await state.clear()
        await message.answer('Сесію публікації втрачено. Почніть знову через /start.')
        return
    if not message.text:
        await message.answer('Поки що ручна публікація приймає текстові повідомлення. Надішліть текст або /cancel.')
        return
    try:
        sent = await bot.send_message(chat_id, message.text, parse_mode='HTML', disable_web_page_preview=False)
        async with await connect() as db:
            await db.execute(
                'INSERT INTO publications(admin_id,chat_id,message_id,kind,body) VALUES(?,?,?,?,?)',
                (message.from_user.id, chat_id, sent.message_id, 'manual', message.text)
            )
            await db.commit()
        await message.answer('✅ Повідомлення опубліковано від імені ТривогаBot UA.')
    except Exception as exc:
        log.exception('Manual publication failed')
        await message.answer(f'Не вдалося опублікувати. Перевірте права бота та ID призначення. Деталі: {type(exc).__name__}.')
    await state.clear()


async def cmd_addchat(message: Message, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    parts = (message.text or '').split(maxsplit=1)
    if len(parts) != 2:
        await message.answer('Використання: /addchat <chat_id>')
        return
    try:
        chat_id = int(parts[1])
        chat = await bot.get_chat(chat_id)
        me = await bot.get_me()
        member = await bot.get_chat_member(chat_id, me.id)
        if member.status not in ('administrator', 'creator'):
            await message.answer('Спочатку надайте боту права адміністратора в цьому каналі або групі.')
            return
        async with await connect() as db:
            await db.execute(
                'INSERT OR REPLACE INTO destinations(chat_id,title,chat_type,enabled) VALUES(?,?,?,1)',
                (chat_id, chat.title or str(chat_id), chat.type)
            )
            await db.commit()
        await message.answer(f'✅ Додано: {chat.title or chat_id}')
    except Exception as exc:
        log.exception('Could not add destination')
        await message.answer(f'Не вдалося додати призначення: {type(exc).__name__}. Перевірте chat_id і права бота.')


async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('Публікацію скасовано.')


async def cb_misc(callback: CallbackQuery):
    if callback.data == 'pub:cancel':
        await callback.message.answer('Скасовано.')
    elif callback.data == 'dest:list':
        async with await connect() as db:
            cur = await db.execute('SELECT title,chat_id FROM destinations WHERE enabled=1 ORDER BY title')
            rows = await cur.fetchall()
        await callback.message.answer('📡 Підключені призначення:\n' + ('\n'.join(f'• {r["title"]} — {r["chat_id"]}' for r in rows) if rows else 'Поки немає.'))
    elif callback.data == 'power:info':
        await callback.message.answer('⚡ Графіки ДТЕК 3.2 та 5.1 поки не підключені до підтвердженого машинного джерела. Бот не публікує вигадані або застарілі графіки. Офіційна перевірка: https://www.dtek-oem.com.ua/ua/shutdowns')
    elif callback.data == 'stats':
        async with await connect() as db:
            cur = await db.execute('SELECT COUNT(*) FROM publications')
            count = (await cur.fetchone())[0]
        await callback.message.answer(f'📊 Усього публікацій: {count}')
    elif callback.data == 'health':
        async with await connect() as db:
            cur = await db.execute('SELECT component,status,details,checked_at FROM health_checks ORDER BY id DESC LIMIT 8')
            rows = await cur.fetchall()
        lines = [f'• {r["component"]}: {r["status"]} ({r["checked_at"]})' for r in rows]
        await callback.message.answer('🩺 Стан системи:\n' + ('\n'.join(lines) if lines else 'Перевірки ще не виконувалися.'))
    await callback.answer()


def alert_message(snapshot) -> str:
    if snapshot.status == 'clear':
        headline = '🟢 Активних повідомлень про повітряну тривогу в Одеській області не знайдено.'
    elif snapshot.scope == 'oblast':
        headline = '🔴 В Одеській області є активне повідомлення про повітряну тривогу.'
    else:
        headline = '🟠 В окремих районах або громадах Одеської області є активні повідомлення про повітряну тривогу.'
    return (
        f'{headline}\n\n'
        f'📍 Масштаб даних: {snapshot.region}. Це не підтверджує окремий статус міста Південне.\n'
        f'🕒 Час джерела: {snapshot.source_timestamp:%d.%m.%Y %H:%M:%S} UTC\n'
        'Джерело: Alerts.in.ua\n'
        '⚠️ Додаткове інформаційне повідомлення. Не замінює офіційні сигнали повітряної тривоги.'
    )


async def alert_monitor(bot: Bot):
    """Poll at a conservative interval; never convert API errors into an all-clear."""
    if not settings.alerts_api_token:
        log.warning('ALERTS_API_TOKEN is empty; automatic alert publishing is disabled')
        return
    while True:
        try:
            snapshot = await fetch_odessa_snapshot(settings.alerts_api_token)
            if not snapshot.is_fresh:
                raise AlertSourceError('Provider snapshot is stale')
            new_state = snapshot.state_key
            saved_state = load_persisted_alert_state()
            previous_state = saved_state.get('state') if saved_state else None
            async with await connect() as db:
                cur = await db.execute("SELECT state FROM source_state WHERE source_key='alerts:odesa'")
                previous = await cur.fetchone()
                if previous is not None:
                    previous_state = previous['state']
                await db.execute(
                    "INSERT INTO source_state(source_key,state,source_time,updated_at) VALUES('alerts:odesa',?,?,CURRENT_TIMESTAMP) "
                    "ON CONFLICT(source_key) DO UPDATE SET state=excluded.state,source_time=excluded.source_time,updated_at=CURRENT_TIMESTAMP",
                    (new_state, snapshot.source_timestamp.isoformat())
                )
                await db.execute(
                    "INSERT INTO health_checks(component,status,details) VALUES('alerts.in.ua','ok',?)",
                    (f'{snapshot.region}; {snapshot.status}; scope={snapshot.scope}; records={snapshot.active_count}',)
                )
                await db.commit()
            save_persisted_alert_state(snapshot)
            if previous_state is None:
                log.info('Initial alerts.in.ua state stored; no transition announcement sent')
            elif previous_state != new_state:
                text = alert_message(snapshot)
                async with await connect() as db:
                    cur = await db.execute('SELECT chat_id FROM destinations WHERE enabled=1')
                    destinations = [row['chat_id'] for row in await cur.fetchall()]
                destinations.extend(settings.destination_chat_ids)
                for destination_chat_id in dict.fromkeys(destinations):
                    try:
                        sent = await bot.send_message(destination_chat_id, text)
                        async with await connect() as db:
                            await db.execute(
                                'INSERT INTO publications(admin_id,chat_id,message_id,kind,body) VALUES(?,?,?,?,?)',
                                (0, destination_chat_id, sent.message_id, 'alert_auto', text)
                            )
                            await db.commit()
                    except Exception:
                        log.exception('Alert post failed for destination %s', destination_chat_id)
                async with await connect() as db:
                    await db.execute(
                        'INSERT OR IGNORE INTO source_events(event_key,region,status,source_time) VALUES(?,?,?,?)',
                        (f'odesa:{new_state}:{snapshot.source_timestamp.isoformat()}', snapshot.region, new_state, snapshot.source_timestamp.isoformat())
                    )
                    await db.commit()
        except AlertSourceError as exc:
            log.error('Alert source unavailable; no status message will be published: %s', exc)
            async with await connect() as db:
                await db.execute(
                    "INSERT INTO health_checks(component,status,details) VALUES('alerts.in.ua','error',?)",
                    (str(exc),)
                )
                await db.commit()
        except Exception:
            log.exception('Unexpected alert monitor failure')
        await asyncio.sleep(max(60, settings.poll_interval_seconds))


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
    monitor_task = asyncio.create_task(alert_monitor(bot), name='alert-monitor')
    run_duration = max(0, int(os.getenv('RUN_DURATION_SECONDS', '0')))
    polling_task = asyncio.create_task(dp.start_polling(bot), name='telegram-polling')
    log.info('ТривогаBot UA started; run_duration=%s', run_duration or 'unlimited')
    try:
        if run_duration:
            try:
                await asyncio.wait_for(asyncio.shield(polling_task), timeout=run_duration)
            except asyncio.TimeoutError:
                log.info('Scheduled run duration reached; stopping polling cleanly')
                await dp.stop_polling()
                await polling_task
        else:
            await polling_task
    finally:
        if not polling_task.done():
            await dp.stop_polling()
            await polling_task
        monitor_task.cancel()
        try:
            await monitor_task
        except asyncio.CancelledError:
            pass
        await bot.session.close()


if __name__ == '__main__':
    asyncio.run(main())
