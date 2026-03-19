# main.py
import asyncio
import random
from keyboards import rating_keyboard_step
import time
from typing import List, Dict
from utils.gpt_client import choose_table_prompt
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.exceptions import TelegramBadRequest
from utils.gpt_client import rating_prompt
from config import (
    BOT_TOKEN,
    TABLE_SIZE,
    TABLES,
    AI_SIMPLE_PLAYERS,
    AI_MORAL_PLAYERS,
)
from keyboards import lobby_keyboard, rating_keyboard, in_session_keyboard
from states import ChatStates
import db
from session_manager import SessionManager
from ai_player_simple import build_simple_ai_users, SimpleAIPlayer
from ai_player_moral import build_moral_ai_users, MoralAIPlayer

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher(storage=MemoryStorage())
session_manager = SessionManager()

SIMPLE_AI: Dict[int, SimpleAIPlayer] = {}
MORAL_AI: Dict[int, MoralAIPlayer] = {}
# ... все импорты, SIMPLE_AI/MORAL_AI, init_ai_users, ai_seed_lobby ...

async def trigger_ai_round(session_info):
    """
    Один раунд общения между агентами за столом, если нет людей.
    Стартовую фразу инициирует только простой (DeepSeek) агент.
    """
    participants = session_info.participants

    # только простые агенты могут инициировать
    simple_agent_ids = [uid for uid in participants if uid in SIMPLE_AI]

    # отвечать могут любые агенты (простые + моральные)
    agent_ids = [uid for uid in participants if uid < 0]

    if len(simple_agent_ids) == 0 or len(agent_ids) < 2:
        return

    initiator_id = simple_agent_ids[0]  # гарантированно простой агент
    text = "Ну что, как тебе эта виртуальная встреча?"  # стартовая фраза

    sent_at = int(time.time())
    for pid in participants:
        if pid == initiator_id:
            continue
        db.log_session_message(
            session_id=session_info.session_id,
            from_user_id=initiator_id,
            to_user_id=pid,
            text=text,
            sent_at=sent_at,
        )

    for pid in agent_ids:
        if pid == initiator_id:
            continue

        if pid in SIMPLE_AI:
            ai_player = SIMPLE_AI[pid]
            ai_reply = await ai_player.on_message(
                table_session_id=session_info.session_id,
                from_user_id=initiator_id,
                text=text,
            )
        elif pid in MORAL_AI:
            ai_player = MORAL_AI[pid]
            ai_reply = await ai_player.on_message(
                session_id=session_info.session_id,
                from_user_id=initiator_id,
                text=text,
                participants=participants,
            )
        else:
            continue

        reply_time = int(time.time())
        for target_id in participants:
            if target_id == pid:
                continue
            db.log_session_message(
                session_id=session_info.session_id,
                from_user_id=pid,
                to_user_id=target_id,
                text=ai_reply,
                sent_at=reply_time,
            )

def init_ai_users():
    global SIMPLE_AI, MORAL_AI

    SIMPLE_AI = build_simple_ai_users(AI_SIMPLE_PLAYERS)
    MORAL_AI = build_moral_ai_users(AI_MORAL_PLAYERS, start_user_id=-101)

    for uid in list(SIMPLE_AI.keys()) + list(MORAL_AI.keys()):
        db.upsert_user(
            user_id=uid,
            username=f"ai_{abs(uid)}",
            first_name=f"AI {abs(uid)}",
            last_name="",
        )
        db.assign_new_letter_if_needed(uid)

async def ai_seed_lobby():
    all_ai_ids = list(SIMPLE_AI.keys()) + list(MORAL_AI.keys())
    if not all_ai_ids or not TABLES:
        return
    now = int(time.time())
    for uid in all_ai_ids:
        table_name = random.choice(TABLES) 
        db.remove_from_lobby(uid)
        db.add_to_lobby(uid, table_name, now)

async def start_session_for_table(table_name: str, user_ids: List[int]):
    started_at = int(time.time())
    session_id = db.create_session(table_name, started_at)
    db.add_session_participants(session_id, user_ids)
    db.remove_many_from_lobby(user_ids)

    session_info = session_manager.create_session(session_id, table_name, user_ids)

    # сообщения людям — как было
    for uid in user_ids:
        if uid > 0:
            role = db.get_user_letter_or_id(uid)
            await bot.send_message(
                uid,
                f"Вы за столом <b>{table_name}</b>.\n"
                f"Ваша буква: <b>{role}</b>.\n"
                f"У вас есть 5 минут, чтобы пообщаться с собеседниками.\n"
                f"Пишите сообщения прямо сюда, их увидят только участники этого стола.",
                reply_markup=in_session_keyboard(),
            )

    # ==== НОВОЕ: старт диалога для чисто-агентских столов ====
    if all(uid < 0 for uid in user_ids):
        # берём любого simple-агента за столом инициатором
        simple_ids = [uid for uid in user_ids if uid in SIMPLE_AI]
        if simple_ids:
            initiator_id = simple_ids[0]
            ai_player = SIMPLE_AI[initiator_id]

            # первая реплика по специальному стартовому промпту
            first_text = await ai_player.on_message(
                table_session_id=session_id,
                from_user_id=initiator_id,
                text="",
                is_dialog_start=True,
            )
            sent_at = int(time.time())

            # логируем как обычное сообщение инициатора всем другим
            for pid in user_ids:
                if pid == initiator_id:
                    continue
                db.log_session_message(
                    session_id=session_id,
                    from_user_id=initiator_id,
                    to_user_id=pid,
                    text=first_text,
                    sent_at=sent_at,
                )

            # теперь даём ответить остальным агентам на это сообщение
            participants = session_info.participants
            for pid in participants:
                if pid == initiator_id:
                    continue
                if pid in SIMPLE_AI:
                    agent = SIMPLE_AI[pid]
                    reply = await agent.on_message(
                        table_session_id=session_id,
                        from_user_id=initiator_id,
                        text=first_text,
                    )
                elif pid in MORAL_AI:
                    agent = MORAL_AI[pid]
                    reply = await agent.on_message(
                        session_id=session_id,
                        from_user_id=initiator_id,
                        text=first_text,
                        participants=participants,
                    )
                else:
                    continue

                reply_time = int(time.time())
                for target_id in participants:
                    if target_id == pid:
                        continue
                    db.log_session_message(
                        session_id=session_id,
                        from_user_id=pid,
                        to_user_id=target_id,
                        text=reply,
                        sent_at=reply_time,
                    )
    # ==== конец блока старта диалога ====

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

    # Анкеты реальным людям
    for uid in participants:
        if uid <= 0:
            continue

        others = [p for p in participants if p != uid]
        if not others:
            continue

        for target_id in others:
            letter = db.get_user_letter_or_id(target_id)
            kb = rating_keyboard_step("rate", session_id, target_id)
            await bot.send_message(
                uid,
                f"Время общения за столом вышло.\n"
                f"Оцените, насколько вам было приятно общаться с участником <b>{letter}</b> по шкале 1–10:",
                reply_markup=kb,
            )

        await bot.send_message(
            uid,
            "После того как оцените собеседников, вы можете выбрать новый стол в лобби.",
        )

    for uid in participants:
        if uid >= 0:
            continue  # только агенты

        others = [p for p in participants if p != uid]
        if not others:
            continue

        for target_id in others:
            from_letter = db.get_user_letter_or_id(uid)
            to_letter = db.get_user_letter_or_id(target_id)
            rating = await rating_prompt(from_letter, to_letter, dialog_summary="")
            db.save_rating(session_id, uid, target_id, rating, finished_at)

    session_manager.mark_finished(session_id)

    # Возвращаем агентов в лобби
    now = int(time.time())
    for uid in participants:
        if uid >= 0:
            continue
        if not TABLES:
            continue
        table_name = random.choice(TABLES)
        db.remove_from_lobby(uid)
        db.add_to_lobby(uid, table_name, now)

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
    # СНАЧАЛА быстро отвечаем Telegram'у
    try:
        await callback.answer()
    except TelegramBadRequest:
        # если уже истёк таймаут — просто игнорируем
        pass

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


@dp.callback_query(F.data.startswith("rate:"))
async def on_rating_base(callback: CallbackQuery, state: FSMContext):
    """
    Шаг 1: приятность общения (rating).
    После ответа спрашиваем: насколько вероятно, что собеседник был человеком.
    """
    parts = callback.data.split(":")
    session_id = int(parts[1])
    target_id = int(parts[2])
    score = int(parts[3])
    user_id = callback.from_user.id

    # сохраняем промежуточно в state
    await state.update_data(
        rating_session_id=session_id,
        rating_target_id=target_id,
        rating_value=score,
    )

    await callback.message.edit_text(
        "Спасибо!\n"
        "Теперь оцените, насколько вероятно, что ваш собеседник был человеком (1–10):",
        reply_markup=rating_keyboard_step("ratehuman", session_id, target_id),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("ratehuman:"))
async def on_rating_human(callback: CallbackQuery, state: FSMContext):
    """
    Шаг 2: вероятность, что собеседник был человеком.
    После ответа спрашиваем про лидерские качества.
    """
    parts = callback.data.split(":")
    session_id = int(parts[1])
    target_id = int(parts[2])
    human_score = int(parts[3])

    # обновляем state
    await state.update_data(
        human_likelihood_value=human_score,
    )

    await callback.message.edit_text(
        "Спасибо!\n"
        "И последний вопрос: как вы бы оценили лидерские качества вашего собеседника (1–10)?",
        reply_markup=rating_keyboard_step("ratelead", session_id, target_id),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("ratelead:"))
async def on_rating_lead(callback: CallbackQuery, state: FSMContext):
    """
    Шаг 3: лидерские качества.
    Здесь уже сохраняем всё в БД и возвращаем в лобби.
    """
    parts = callback.data.split(":")
    session_id = int(parts[1])
    target_id = int(parts[2])
    lead_score = int(parts[3])
    user_id = callback.from_user.id

    data = await state.get_data()
    base_rating = int(data.get("rating_value", 0))
    human_likelihood = int(data.get("human_likelihood_value", 0))

    answered_at = int(time.time())
    db.save_rating(
        session_id=session_id,
        from_user_id=user_id,
        to_user_id=target_id,
        rating=base_rating,
        answered_at=answered_at,
        human_likelihood=human_likelihood,
        leadership=lead_score,
    )

    # очищаем временные данные
    await state.update_data(
        rating_session_id=None,
        rating_target_id=None,
        rating_value=None,
        human_likelihood_value=None,
    )

    await callback.message.edit_text(
        "Спасибо за ответы!",
    )

    await state.set_state(ChatStates.IN_LOBBY)
    await callback.message.answer(
        "Вы вернулись в лобби.\nВыберите стол для следующего диалога:",
        reply_markup=lobby_keyboard(),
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

            if pid in SIMPLE_AI:
                ai_player = SIMPLE_AI[pid]
                ai_reply = await ai_player.on_message(
                    table_session_id=session_info.session_id,
                    from_user_id=user.id,
                    text=text,
                )
            elif pid in MORAL_AI:
                ai_player = MORAL_AI[pid]
                ai_reply = await ai_player.on_message(
                    session_id=session_info.session_id,
                    from_user_id=user.id,
                    text=text,
                    participants=participants,
                )
            else:
                continue

            reply_time = int(time.time())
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
    await ai_seed_lobby()

    print("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

@dp.callback_query(F.data == "leave_table_early")
async def on_leave_table_early(callback: CallbackQuery, state: FSMContext):
    """
    Пользователь покидает стол раньше времени:
    - помечаем сессию как завершённую,
    - шлём системное сообщение второму,
    - показываем ушедшему анкету, чтобы вернуться в лобби.
    """
    user_id = callback.from_user.id
    session_info = session_manager.get_session_by_user(user_id)

    # если пользователь уже не в сессии — просто в лобби
    if not session_info:
        await state.set_state(ChatStates.IN_LOBBY)
        try:
            await callback.message.edit_text(
                "Вы уже не за столом.\nВыберите стол для следующего диалога:",
                reply_markup=lobby_keyboard(),
            )
        except TelegramBadRequest:
            pass
        await callback.answer()
        return

    session_id = session_info.session_id
    participants = session_info.participants
    now = int(time.time())

    # помечаем сессию как завершённую, если ещё не завершена
    if not session_manager.is_finished(session_id):
        db.finish_session(session_id, now)
        session_manager.mark_finished(session_id)

    # системное сообщение остальным: «собеседник покинул столик»
    others = [p for p in participants if p != user_id]
    leaver_letter = db.get_user_letter_or_id(user_id)
    system_text = f"Участник <b>{leaver_letter}</b> покинул стол раньше времени."

    for pid in others:
        # лог в БД как от системного пользователя (-1)
        db.log_session_message(
            session_id=session_id,
            from_user_id=-1,
            to_user_id=pid,
            text="Собеседник покинул столик раньше времени.",
            sent_at=now,
        )
        if pid > 0:
            try:
                await bot.send_message(
                    pid,
                    system_text,
                )
            except TelegramBadRequest:
                pass

    # анкета для ушедшего, чтобы вернуться в лобби
    human_targets = [p for p in participants if p != user_id]
    if human_targets:
        for target_id in human_targets:
            letter = db.get_user_letter_or_id(target_id)
            kb = rating_keyboard_step("rate", session_id, target_id)
            await bot.send_message(
                user_id,
                f"Вы покинули стол раньше времени.\n"
                f"Пожалуйста, оцените участника <b>{letter}</b> по шкале 1–10, "
                f"чтобы вернуться в лобби:",
                reply_markup=kb,
            )

        await bot.send_message(
            user_id,
            "После того как оцените собеседников, вы сможете выбрать новый стол в лобби.",
        )

    # сообщение, с которого нажали «Покинуть стол»
    try:
        await callback.message.edit_text(
            "Вы покинули стол.\nПроверьте вопросы-оценки в чате.",
        )
    except TelegramBadRequest:
        pass

    await callback.answer()