import asyncio
import time
from typing import List

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.exceptions import TelegramBadRequest

from config import BOT_TOKEN, TABLE_SIZE, TABLES
from keyboards import lobby_keyboard, rating_keyboard
from states import ChatStates
import db
from session_manager import SessionManager
from ai_player import AI_INSTANCES, AI_USER_IDS

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher(storage=MemoryStorage())
session_manager = SessionManager()


def init_ai_users():
    """
    Регистрируем всех агентов в таблице users и выдаём им буквы.
    user_id для агентов отрицательные, в AI_USER_IDS.
    """
    for uid in AI_USER_IDS:
        db.upsert_user(
            user_id=uid,
            username=f"ai_{abs(uid)}",
            first_name=f"AI {abs(uid)}",
            last_name="",
        )
        db.assign_new_letter_if_needed(uid)


async def ai_seed_lobby():
    """
    Рассаживаем агентов по столам в лобби.
    Простой вариант: крутим по TABLES циклом и кладём по одному агенту.
    """
    if not TABLES:
        return
    table_count = len(TABLES)
    now = int(time.time())
    for idx, uid in enumerate(AI_USER_IDS):
        table_name = TABLES[idx % table_count]
        db.remove_from_lobby(uid)
        db.add_to_lobby(uid, table_name, now)


async def start_session_for_table(table_name: str, user_ids: List[int]):
    started_at = int(time.time())
    session_id = db.create_session(table_name, started_at)
    db.add_session_participants(session_id, user_ids)
    db.remove_many_from_lobby(user_ids)

    session_info = session_manager.create_session(session_id, table_name, user_ids)

    for uid in user_ids:
        # только реальным людям шлём Telegram-сообщение
        if uid > 0:
            role = db.get_user_letter_or_id(uid)
            await bot.send_message(
                uid,
                f"Вы за столом <b>{table_name}</b>.\n"
                f"Ваша буква: <b>{role}</b>.\n"
                f"У вас есть 5 минут, чтобы пообщаться с собеседником.\n"
                f"Пишите сообщения прямо сюда, их увидят только участники этого стола.",
            )

    delay = session_info.finishes_at - started_at
    asyncio.create_task(finish_session_later(session_info.session_id, delay=delay))


async def finish_session_later(session_id: int, delay: int):
    await asyncio.sleep(delay)
    await finish_session(session_id)


async def finish_session(session_id: int):
    finished_at = int(time.time())
    db.finish_session(session_id, finished_at)

    participants = db.get_session_participants(session_id)
    if not participants:
        session_manager.mark_finished(session_id)
        return

    # Анкеты рассылаем только реальным людям (user_id > 0)
    for uid in participants:
        if uid <= 0:
            continue

        others = [p for p in participants if p != uid]
        if not others:
            continue

        for target_id in others:
            letter = db.get_user_letter_or_id(target_id)
            kb = rating_keyboard(session_id, target_id)
            await bot.send_message(
                uid,
                f"Время общения за столом вышло.\n"
                f"Оцените, насколько вам было приятно общаться с участником <b>{letter}</b> по шкале от 1 до 10:",
                reply_markup=kb,
            )

        await bot.send_message(
            uid,
            "После того как оцените собеседников, вы можете выбрать новый стол в лобби.",
        )

    # тут можно добавить автогенерацию оценок от агентов (save_rating), если нужно

    session_manager.mark_finished(session_id)


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    db.init_db()
    db.upsert_user(
        user_id=message.from_user.id,
        username=message.from_user.username or "",
        first_name=message.from_user.first_name or "",
        last_name=message.from_user.last_name or "",
    )

    letter = db.assign_new_letter_if_needed(message.from_user.id)

    await state.set_state(ChatStates.IN_LOBBY)
    await message.answer(
        f"Добро пожаловать в лобби!\n"
        f"Ваша буква: <b>{letter}</b>.\n"
        f"Выберите стол, за которым хотите посидеть:",
        reply_markup=lobby_keyboard(),
    )


@dp.callback_query(F.data == "leave_lobby")
async def on_leave_lobby(callback: CallbackQuery, state: FSMContext):
    user = callback.from_user
    db.remove_from_lobby(user.id)
    await state.set_state(ChatStates.IN_LOBBY)
    try:
        await callback.message.edit_text(
            "Вы вышли из очереди.\nЕсли захотите вернуться — снова выберите стол:",
            reply_markup=lobby_keyboard(),
        )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
    await callback.answer("Вы покинули стол", show_alert=False)


@dp.callback_query(F.data.startswith("table:"))
async def on_table_selected(callback: CallbackQuery, state: FSMContext):
    table_name = callback.data.split(":", 1)[1]
    user = callback.from_user

    db.upsert_user(
        user_id=user.id,
        username=user.username or "",
        first_name=user.first_name or "",
        last_name=user.last_name or "",
    )

    letter = db.assign_new_letter_if_needed(user.id)

    db.remove_from_lobby(user.id)
    joined_at = int(time.time())
    db.add_to_lobby(user.id, table_name, joined_at)

    await state.set_state(ChatStates.IN_LOBBY)
    try:
        await callback.message.edit_text(
            f"Вы выбрали: <b>{table_name}</b>.\n"
            f"Ваша буква: <b>{letter}</b>.\n"
            f"Ожидаем, пока за этим столом соберутся ещё участники...\n"
            f"Вы всегда можете нажать \"Покинуть стол / лобби\".",
            reply_markup=lobby_keyboard(),
        )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise

    waiting = db.get_waiting_for_table(table_name, TABLE_SIZE)
    if len(waiting) == TABLE_SIZE:
        await start_session_for_table(table_name, waiting)

    await callback.answer()


@dp.callback_query(F.data.startswith("rate:"))
async def on_rating(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split(":")
    session_id = int(parts[1])
    target_id = int(parts[2])
    score = int(parts[3])
    user_id = callback.from_user.id

    answered_at = int(time.time())
    db.save_rating(session_id, user_id, target_id, score, answered_at)

    await callback.message.edit_text(
        "Спасибо за оценку! Если есть ещё участники для оценки, вопросы уже отправлены.",
    )
    await callback.answer()


@dp.message()
async def all_messages(message: Message, state: FSMContext):
    user = message.from_user
    text = message.text or ""
    db.upsert_user(
        user_id=user.id,
        username=user.username or "",
        first_name=user.first_name or "",
        last_name=user.last_name or "",
    )

    session_info = session_manager.get_session_by_user(user.id)

    if session_info:
        if session_manager.is_finished(session_info.session_id):
            await state.set_state(ChatStates.IN_LOBBY)
            await message.answer(
                "Время общения за столом уже вышло.\n"
                "Проверьте вопросы-оценки и после этого выберите новый стол:",
                reply_markup=lobby_keyboard(),
            )
            return

        participants = session_info.participants
        sent_at = int(time.time())

        # логируем сообщение пользователя всем
        for pid in participants:
            if pid == user.id:
                continue
            db.log_session_message(
                session_id=session_info.session_id,
                from_user_id=user.id,
                to_user_id=pid,
                text=text,
                sent_at=sent_at,
            )

        # рассылаем людям
        for pid in participants:
            if pid == user.id or pid <= 0:
                continue
            sender_name = db.get_user_letter_or_id(user.id)
            await bot.send_message(
                pid,
                f"<b>{sender_name}:</b> {text}",
            )

        # агенты отвечают и их ответ уходит всем людям
        for pid in participants:
            if pid >= 0:
                continue  # только агенты
            ai_player = AI_INSTANCES.get(pid)
            if not ai_player:
                continue
            ai_reply = await ai_player.on_message(
                table_session_id=session_info.session_id,
                from_user_id=user.id,
                text=text,
            )
            reply_time = int(time.time())
            # лог ответа агента
            for human_id in participants:
                if human_id <= 0:
                    continue
                db.log_session_message(
                    session_id=session_info.session_id,
                    from_user_id=pid,
                    to_user_id=human_id,
                    text=ai_reply,
                    sent_at=reply_time,
                )
                sender_name = db.get_user_letter_or_id(pid)
                await bot.send_message(
                    human_id,
                    f"<b>{sender_name}:</b> {ai_reply}",
                )

        await state.set_state(ChatStates.IN_SESSION)
        return

    await state.set_state(ChatStates.IN_LOBBY)
    await message.answer(
        "Сейчас вы в лобби.\nВыберите стол для общения:",
        reply_markup=lobby_keyboard(),
    )


async def main():
    db.init_db()
    init_ai_users()
    await ai_seed_lobby()  # рассадили агентов по столам

    print("Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())