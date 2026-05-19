"""
🎯 PROFESSIONAL QUIZ BOT
━━━━━━━━━━━━━━━━━━━━━━━
Aiogram 3.x | Python 3.10+
Author: Professional Quiz Bot System

pip install aiogram aiosqlite
"""

import asyncio
import logging
import os
import random
import string
from datetime import datetime
from typing import Optional

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

import aiosqlite

# ─────────────────────────────────────────────
# ⚙️ SOZLAMALAR
# ─────────────────────────────────────────────
BOT_TOKEN = getenv("BOT_TOKEN")
DB_PATH = "quiz_bot.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("QuizBot")

# ─────────────────────────────────────────────
# 📚 SAVOLLAR BAZASI
# ─────────────────────────────────────────────
QUESTIONS = [
    {
        "question": "🧮 Python'da list comprehension nima?",
        "options": [
            "A) Ro'yxat elementlarini tushunish usuli",
            "B) Bir qatorda ro'yxat yaratish sintaksisi",
            "C) Ro'yxatni saralash metodi",
            "D) Ro'yxat uzunligini hisoblash",
        ],
        "correct": 1,
        "explanation": "List comprehension - bir qatorda ro'yxat yaratishning qisqa va samarali usuli: [x for x in range(10)]",
    },
    {
        "question": "🌐 HTTP status kodi 404 nimani bildiradi?",
        "options": [
            "A) Server xatosi",
            "B) Muvaffaqiyatli so'rov",
            "C) Sahifa topilmadi",
            "D) Ruxsat yo'q",
        ],
        "correct": 2,
        "explanation": "404 - Not Found. Bu server so'ralgan resursni topa olmaganini bildiradi.",
    },
    {
        "question": "🗄️ SQL'da PRIMARY KEY nima?",
        "options": [
            "A) Jadvalning asosiy nomi",
            "B) Har bir qatorni noyob identifikatsiya qiluvchi kalit",
            "C) Jadval ustunlari soni",
            "D) Ma'lumotlar bazasi paroli",
        ],
        "correct": 1,
        "explanation": "PRIMARY KEY - jadvalning har bir qatorini noyob tarzda identifikatsiya qiluvchi ustun yoki ustunlar to'plami.",
    },
    {
        "question": "🐍 Python'da decorator nima qiladi?",
        "options": [
            "A) Kodni chiroyli ko'rsatadi",
            "B) Funksiyani o'zgartirmasdan uning xatti-harakatini kengaytiradi",
            "C) O'zgaruvchilarni e'lon qiladi",
            "D) Modullarni import qiladi",
        ],
        "correct": 1,
        "explanation": "Decorator (@symbol) - funksiya yoki klassni o'zgartirmasdan uning xatti-harakatini kengaytiruvchi maxsus funksiya.",
    },
    {
        "question": "⚡ Async/Await nima uchun ishlatiladi?",
        "options": [
            "A) Kodni tezlashtirish uchun",
            "B) Asinxron operatsiyalarni boshqarish uchun",
            "C) Xatolarni ushlab olish uchun",
            "D) Fayllarni o'qish uchun",
        ],
        "correct": 1,
        "explanation": "Async/Await - asinxron dasturlash uchun ishlatiladi. I/O amallarini bloklashsiz bajarish imkonini beradi.",
    },
    {
        "question": "🔐 JWT nima?",
        "options": [
            "A) JavaScript Web Tool",
            "B) JSON Web Token - autentifikatsiya uchun token",
            "C) Java Web Technology",
            "D) Joint Web Transfer",
        ],
        "correct": 1,
        "explanation": "JWT (JSON Web Token) - foydalanuvchilarni autentifikatsiya qilish va ma'lumotlarni xavfsiz uzatish uchun standart.",
    },
    {
        "question": "📦 Docker nima?",
        "options": [
            "A) Ma'lumotlar bazasi",
            "B) Ilovalarni konteynerlashtirish platformasi",
            "C) Dasturlash tili",
            "D) Veb-server",
        ],
        "correct": 1,
        "explanation": "Docker - ilovalarni izolyatsiyalangan konteynerlarda ishga tushirish imkonini beruvchi platforma.",
    },
    {
        "question": "🌿 Git'da 'merge' va 'rebase' farqi nima?",
        "options": [
            "A) Farqi yo'q, ikkalasi bir xil",
            "B) Merge tarix saqlaydi, rebase tarixni qayta yozadi",
            "C) Rebase yangi branch yaratadi",
            "D) Merge faqat local o'zgarishlar uchun",
        ],
        "correct": 1,
        "explanation": "Merge - branchlarni birlashtiradi va tarixni saqlaydi. Rebase - o'zgarishlarni yangi asosga ko'chiradi va tarixni qayta yozadi.",
    },
    {
        "question": "🏗️ OOP'da polymorphism nima?",
        "options": [
            "A) Bir xil nomli ob'ektlar yaratish",
            "B) Turli ob'ektlarning bir xil interfeys orqali turlicha ishlashi",
            "C) Ob'ektlarni nusxalash",
            "D) Klasslarni meros qilish",
        ],
        "correct": 1,
        "explanation": "Polymorphism - turli klasslarning ob'ektlari bir xil metod nomiga ega bo'lib, turlicha ishlashi mumkin.",
    },
    {
        "question": "🚀 REST API'da GET metodi nima qiladi?",
        "options": [
            "A) Ma'lumot yaratadi",
            "B) Ma'lumotni o'chiradi",
            "C) Ma'lumotni oladi/o'qiydi",
            "D) Ma'lumotni yangilaydi",
        ],
        "correct": 2,
        "explanation": "GET - serverdan ma'lumot olish uchun ishlatiladi. Faqat o'qish amaliyoti, ma'lumotlarni o'zgartirmaydi.",
    },
]

# ─────────────────────────────────────────────
# 🗃️ DATABASE MANAGER
# ─────────────────────────────────────────────
class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def init(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    language TEXT DEFAULT 'uz',
                    notification INTEGER DEFAULT 1,
                    joined_at TEXT,
                    total_games INTEGER DEFAULT 0,
                    total_correct INTEGER DEFAULT 0,
                    total_questions INTEGER DEFAULT 0,
                    best_score INTEGER DEFAULT 0,
                    rating_points INTEGER DEFAULT 0
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS game_rooms (
                    room_id TEXT PRIMARY KEY,
                    host_id INTEGER,
                    host_name TEXT,
                    status TEXT DEFAULT 'waiting',
                    max_players INTEGER DEFAULT 4,
                    current_players INTEGER DEFAULT 1,
                    created_at TEXT
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS room_players (
                    room_id TEXT,
                    user_id INTEGER,
                    user_name TEXT,
                    score INTEGER DEFAULT 0,
                    joined_at TEXT,
                    PRIMARY KEY (room_id, user_id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS game_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    mode TEXT,
                    score INTEGER,
                    total_questions INTEGER,
                    played_at TEXT
                )
            """)
            await db.commit()
        logger.info("✅ Database initialized")

    async def get_user(self, user_id: int) -> Optional[dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def register_user(self, user_id: int, username: str, full_name: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT OR IGNORE INTO users
                   (user_id, username, full_name, joined_at) VALUES (?, ?, ?, ?)""",
                (user_id, username or "unknown", full_name, datetime.now().isoformat()),
            )
            await db.commit()

    async def update_stats(self, user_id: int, correct: int, total: int):
        score = correct
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users SET
                    total_games = total_games + 1,
                    total_correct = total_correct + ?,
                    total_questions = total_questions + ?,
                    best_score = MAX(best_score, ?),
                    rating_points = rating_points + ?
                WHERE user_id = ?
            """, (correct, total, score, correct * 10, user_id))
            await db.execute("""
                INSERT INTO game_history (user_id, mode, score, total_questions, played_at)
                VALUES (?, 'solo', ?, ?, ?)
            """, (user_id, correct, total, datetime.now().isoformat()))
            await db.commit()

    async def get_top_players(self, limit: int = 10) -> list:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("""
                SELECT full_name, username, rating_points, total_games, best_score
                FROM users ORDER BY rating_points DESC LIMIT ?
            """, (limit,)) as cursor:
                return [dict(row) for row in await cursor.fetchall()]

    async def create_room(self, room_id: str, host_id: int, host_name: str) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute("""
                    INSERT INTO game_rooms (room_id, host_id, host_name, created_at)
                    VALUES (?, ?, ?, ?)
                """, (room_id, host_id, host_name, datetime.now().isoformat()))
                await db.execute("""
                    INSERT INTO room_players (room_id, user_id, user_name, joined_at)
                    VALUES (?, ?, ?, ?)
                """, (room_id, host_id, host_name, datetime.now().isoformat()))
                await db.commit()
                return True
            except Exception as e:
                logger.error(f"Room create error: {e}")
                return False

    async def join_room(self, room_id: str, user_id: int, user_name: str) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM game_rooms WHERE room_id = ?", (room_id,)
            ) as cursor:
                room = await cursor.fetchone()
                if not room:
                    return {"success": False, "error": "Xona topilmadi!"}
                room = dict(room)
                if room["status"] != "waiting":
                    return {"success": False, "error": "O'yin allaqachon boshlangan!"}
                if room["current_players"] >= room["max_players"]:
                    return {"success": False, "error": "Xona to'lgan!"}

            async with db.execute(
                "SELECT 1 FROM room_players WHERE room_id=? AND user_id=?",
                (room_id, user_id)
            ) as c:
                if await c.fetchone():
                    return {"success": False, "error": "Siz allaqachon bu xonadasiz!"}

            await db.execute("""
                INSERT INTO room_players (room_id, user_id, user_name, joined_at)
                VALUES (?, ?, ?, ?)
            """, (room_id, user_id, user_name, datetime.now().isoformat()))
            await db.execute("""
                UPDATE game_rooms SET current_players = current_players + 1 WHERE room_id = ?
            """, (room_id,))
            await db.commit()
            return {"success": True, "room": room}

    async def get_room_players(self, room_id: str) -> list:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM room_players WHERE room_id = ?", (room_id,)
            ) as cursor:
                return [dict(row) for row in await cursor.fetchall()]

    async def update_setting(self, user_id: int, field: str, value):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"UPDATE users SET {field} = ? WHERE user_id = ?", (value, user_id)
            )
            await db.commit()


# ─────────────────────────────────────────────
# 📊 FSM STATES
# ─────────────────────────────────────────────
class SoloGame(StatesGroup):
    playing = State()


class TeamGame(StatesGroup):
    selecting_mode = State()
    creating_room = State()
    joining_room = State()
    in_room = State()
    playing = State()


# ─────────────────────────────────────────────
# 🎹 KEYBOARD BUILDERS
# ─────────────────────────────────────────────
def main_menu_kb() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="🎯 Solo Rejim", callback_data="solo_mode"),
            InlineKeyboardButton(text="👥 Jamoa Rejimi", callback_data="team_mode"),
        ],
        [
            InlineKeyboardButton(text="🏆 Reyting", callback_data="rating"),
            InlineKeyboardButton(text="👤 Profil", callback_data="profile"),
        ],
        [InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="settings")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def team_mode_kb() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🔍 O'yinchilar qidirish", callback_data="find_players")],
        [InlineKeyboardButton(text="🏠 Shaxsiy xona ochish", callback_data="create_room")],
        [InlineKeyboardButton(text="🚪 Shaxsiy xonaga qo'shilish", callback_data="join_room")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def answer_kb(question_idx: int) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="A", callback_data=f"ans_{question_idx}_0"),
            InlineKeyboardButton(text="B", callback_data=f"ans_{question_idx}_1"),
        ],
        [
            InlineKeyboardButton(text="C", callback_data=f"ans_{question_idx}_2"),
            InlineKeyboardButton(text="D", callback_data=f"ans_{question_idx}_3"),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def settings_kb(user: dict) -> InlineKeyboardMarkup:
    notif_text = "🔔 Bildirishnoma: Yoqiq ✅" if user["notification"] else "🔕 Bildirishnoma: O'chiq ❌"
    lang_text = "🇺🇿 Til: O'zbek" if user["language"] == "uz" else "🇷🇺 Til: Rus"
    buttons = [
        [InlineKeyboardButton(text=notif_text, callback_data="toggle_notif")],
        [InlineKeyboardButton(text=lang_text, callback_data="toggle_lang")],
        [InlineKeyboardButton(text="🗑 Hisobni tozalash", callback_data="reset_stats")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_main")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🔙 Bosh menyu", callback_data="back_main")]]
    )


def room_kb(room_id: str, is_host: bool) -> InlineKeyboardMarkup:
    buttons = []
    if is_host:
        buttons.append([InlineKeyboardButton(text="▶️ O'yinni boshlash", callback_data=f"start_room_{room_id}")])
    buttons.append([InlineKeyboardButton(text="🚪 Xonadan chiqish", callback_data="leave_room")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ─────────────────────────────────────────────
# 🤖 ROUTER & HANDLERS
# ─────────────────────────────────────────────
router = Router()
db = Database(DB_PATH)

game_sessions: dict = {}
room_sessions: dict = {}


# ── /start ──
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    await db.register_user(user.id, user.username, user.full_name)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>QUIZ BOT</b> ga xush kelibsiz!\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👋 Salom, <b>{user.full_name}</b>!\n\n"
        f"🧠 Bilimingizni sinab ko'ring va do'stlaringiz bilan musobaqalashing!\n\n"
        f"⬇️ Quyidagi bo'limlardan birini tanlang:"
    )
    await message.answer(text, reply_markup=main_menu_kb())


# ── BACK TO MAIN ──
@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = callback.from_user
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>QUIZ BOT</b> — Bosh Menyu\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👋 <b>{user.full_name}</b>, nima qilamiz?\n\n"
        f"⬇️ Bo'limni tanlang:"
    )
    await callback.message.edit_text(text, reply_markup=main_menu_kb())


# ════════════════════════════════════════
# 🎯 SOLO MODE
# ════════════════════════════════════════
@router.callback_query(F.data == "solo_mode")
async def solo_mode(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    selected_qs = random.sample(QUESTIONS, min(5, len(QUESTIONS)))
    game_sessions[user_id] = {
        "questions": selected_qs,
        "current": 0,
        "correct": 0,
        "start_time": datetime.now(),
    }
    await state.set_state(SoloGame.playing)
    await send_question(callback.message, user_id, edit=True)


async def send_question(message: Message, user_id: int, edit: bool = False):
    session = game_sessions.get(user_id)
    if not session:
        return
    idx = session["current"]
    questions = session["questions"]
    if idx >= len(questions):
        return

    q = questions[idx]
    total = len(questions)
    progress_bar = "🟩" * (idx + 1) + "⬜" * (total - idx - 1)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>SOLO REJIM</b> | {idx + 1}/{total} savol\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{progress_bar}\n\n"
        f"❓ <b>{q['question']}</b>\n\n"
    )
    for opt in q["options"]:
        text += f"  {opt}\n"
    text += "\n⏱ Javobingizni tanlang:"

    kb = answer_kb(idx)
    if edit:
        try:
            await message.edit_text(text, reply_markup=kb)
        except Exception:
            await message.answer(text, reply_markup=kb)
    else:
        await message.answer(text, reply_markup=kb)


@router.callback_query(SoloGame.playing, F.data.startswith("ans_"))
async def handle_answer(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    session = game_sessions.get(user_id)
    if not session:
        return

    parts = callback.data.split("_")
    q_idx = int(parts[1])
    ans_idx = int(parts[2])

    if q_idx != session["current"]:
        await callback.answer("Bu savol o'tib ketgan!", show_alert=True)
        return

    q = session["questions"][q_idx]
    correct = q["correct"]
    is_correct = ans_idx == correct

    if is_correct:
        session["correct"] += 1
        result_text = "✅ <b>To'g'ri!</b>"
    else:
        correct_letter = ["A", "B", "C", "D"][correct]
        result_text = f"❌ <b>Noto'g'ri!</b> To'g'ri javob: <b>{correct_letter}</b>"

    explanation = q.get("explanation", "")
    feedback = (
        f"{result_text}\n\n"
        f"💡 <i>{explanation}</i>\n\n"
        f"{'━' * 20}"
    )
    await callback.answer(
        "✅ To'g'ri!" if is_correct else "❌ Noto'g'ri!",
        show_alert=False
    )

    session["current"] += 1

    if session["current"] >= len(session["questions"]):
        await show_solo_result(callback.message, user_id, state, feedback)
    else:
        total = len(session["questions"])
        next_q = session["questions"][session["current"]]
        progress_bar = "🟩" * session["current"] + "⬜" * (total - session["current"])

        text = (
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 <b>SOLO REJIM</b> | {session['current'] + 1}/{total} savol\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{progress_bar}\n\n"
            f"{feedback}\n\n"
            f"❓ <b>{next_q['question']}</b>\n\n"
        )
        for opt in next_q["options"]:
            text += f"  {opt}\n"
        text += "\n⏱ Javobingizni tanlang:"

        await callback.message.edit_text(text, reply_markup=answer_kb(session["current"]))


async def show_solo_result(message: Message, user_id: int, state: FSMContext, last_feedback: str = ""):
    session = game_sessions.pop(user_id, {})
    if not session:
        return

    correct = session["correct"]
    total = len(session["questions"])
    duration = (datetime.now() - session["start_time"]).seconds
    percentage = (correct / total) * 100

    if percentage == 100:
        medal = "🥇 MUKAMMAL!"
        stars = "⭐⭐⭐⭐⭐"
    elif percentage >= 80:
        medal = "🥈 A'LO!"
        stars = "⭐⭐⭐⭐"
    elif percentage >= 60:
        medal = "🥉 YAXSHI!"
        stars = "⭐⭐⭐"
    elif percentage >= 40:
        medal = "📚 O'rta"
        stars = "⭐⭐"
    else:
        medal = "💪 Harakat qiling!"
        stars = "⭐"

    earned_points = correct * 10
    await db.update_stats(user_id, correct, total)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏆 <b>O'YIN TUGADI!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{last_feedback}\n\n"
        f"{stars}\n"
        f"🎖 <b>{medal}</b>\n\n"
        f"📊 <b>Natijangiz:</b>\n"
        f"  ✅ To'g'ri: <b>{correct}/{total}</b>\n"
        f"  📈 Foiz: <b>{percentage:.0f}%</b>\n"
        f"  ⏱ Vaqt: <b>{duration} soniya</b>\n"
        f"  💎 Bal: <b>+{earned_points} point</b>\n\n"
        f"🔄 Yana urinib ko'rasizmi?"
    )
    retry_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Qayta o'ynash", callback_data="solo_mode"),
            InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="back_main"),
        ]
    ])
    await state.clear()
    await message.edit_text(text, reply_markup=retry_kb)


# ════════════════════════════════════════
# 👥 TEAM MODE
# ════════════════════════════════════════
@router.callback_query(F.data == "team_mode")
async def team_mode(callback: CallbackQuery, state: FSMContext):
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 <b>JAMOA REJIMI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎮 Do'stlaringiz bilan birga o'ynang!\n\n"
        f"🔍 <b>O'yinchilar qidirish</b> — tasodifiy raqiblar\n"
        f"🏠 <b>Shaxsiy xona ochish</b> — o'z xonangiz\n"
        f"🚪 <b>Xonaga qo'shilish</b> — kod bilan kirish\n\n"
        f"Nima qilamiz?"
    )
    await callback.message.edit_text(text, reply_markup=team_mode_kb())


@router.callback_query(F.data == "find_players")
async def find_players(callback: CallbackQuery):
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔍 <b>O'YINCHILAR QIDIRISH</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"⏳ Boshqa o'yinchilar qidirilmoqda...\n\n"
        f"👤 Kutish navbatidagi o'yinchilar: <b>0</b>\n\n"
        f"💡 Hozircha bu funksiya test rejimida.\n"
        f"Shaxsiy xona ochib, do'stlaringizni taklif qiling!"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Xona ochish", callback_data="create_room")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="team_mode")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)


@router.callback_query(F.data == "create_room")
async def create_room(callback: CallbackQuery, state: FSMContext):
    user = callback.from_user
    room_id = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    success = await db.create_room(room_id, user.id, user.full_name)

    if not success:
        await callback.answer("Xona yaratishda xato!", show_alert=True)
        return

    await state.update_data(room_id=room_id, is_host=True)
    await state.set_state(TeamGame.in_room)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏠 <b>XONA YARATILDI!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔑 Xona kodi: <code>{room_id}</code>\n"
        f"👑 Host: <b>{user.full_name}</b>\n\n"
        f"👥 <b>O'yinchilar (1/4):</b>\n"
        f"  1. 👑 {user.full_name}\n\n"
        f"📢 Kodni do'stlaringizga yuboring!\n"
        f"O'yinni boshlash uchun kamida 2 kishi kerak.\n\n"
        f"⏳ O'yinchilar kutilmoqda..."
    )
    await callback.message.edit_text(text, reply_markup=room_kb(room_id, is_host=True))


@router.callback_query(F.data == "join_room")
async def join_room_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(TeamGame.joining_room)
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚪 <b>XONAGA QO'SHILISH</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔑 Xona kodini kiriting:\n\n"
        f"<i>Masalan: AB12CD</i>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="team_mode")]
    ])
    await callback.message.edit_text(text, reply_markup=kb)


@router.message(TeamGame.joining_room)
async def process_room_code(message: Message, state: FSMContext):
    room_id = message.text.strip().upper()
    user = message.from_user

    result = await db.join_room(room_id, user.id, user.full_name)

    if not result["success"]:
        await message.answer(
            f"❌ <b>Xato:</b> {result['error']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Qayta urinish", callback_data="join_room")],
                [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="back_main")],
            ])
        )
        return

    players = await db.get_room_players(room_id)
    await state.update_data(room_id=room_id, is_host=False)
    await state.set_state(TeamGame.in_room)

    players_text = ""
    for i, p in enumerate(players, 1):
        players_text += f"  {i}. {p['user_name']}\n"

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ <b>XONAGA QO'SHILDINGIZ!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔑 Xona: <code>{room_id}</code>\n\n"
        f"👥 <b>O'yinchilar ({len(players)}/4):</b>\n"
        f"{players_text}\n"
        f"⏳ Host o'yinni boshlaguncha kuting..."
    )
    await message.answer(text, reply_markup=room_kb(room_id, is_host=False))


@router.callback_query(F.data.startswith("start_room_"))
async def start_room_game(callback: CallbackQuery, state: FSMContext):
    room_id = callback.data.split("start_room_")[1]
    players = await db.get_room_players(room_id)

    if len(players) < 1:
        await callback.answer("Kamida 1 kishi kerak!", show_alert=True)
        return

    selected_qs = random.sample(QUESTIONS, min(5, len(QUESTIONS)))
    room_sessions[room_id] = {
        "questions": selected_qs,
        "current": 0,
        "scores": {p["user_id"]: 0 for p in players},
        "players": {p["user_id"]: p["user_name"] for p in players},
        "answered": {},
    }

    await state.set_state(TeamGame.playing)
    await state.update_data(room_id=room_id)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚀 <b>O'YIN BOSHLANDI!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏠 Xona: <code>{room_id}</code>\n"
        f"👥 O'yinchilar: {len(players)} kishi\n"
        f"📝 Savollar: 5 ta\n\n"
        f"🍀 Omad tilaymiz!"
    )
    await callback.message.edit_text(text)
    await asyncio.sleep(2)

    q = selected_qs[0]
    q_text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 <b>JAMOA REJIMI</b> | 1/5 savol\n"
        f"🏠 Xona: <code>{room_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"❓ <b>{q['question']}</b>\n\n"
    )
    for opt in q["options"]:
        q_text += f"  {opt}\n"
    q_text += "\n⏱ Javobingizni tanlang:"

    await callback.message.answer(q_text, reply_markup=answer_kb(0))


@router.callback_query(F.data == "leave_room")
async def leave_room(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🚪 <b>Xonadan chiqdingiz</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Bosh menyuga qaytdingiz."
    )
    await callback.message.edit_text(text, reply_markup=back_kb())


# ════════════════════════════════════════
# 🏆 RATING
# ════════════════════════════════════════
@router.callback_query(F.data == "rating")
async def show_rating(callback: CallbackQuery):
    top_players = await db.get_top_players(10)

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏆 <b>REYTING JADVALI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7

    if not top_players:
        text += "😔 Hali hech kim o'ynamagan.\nBirinchi bo'ling!\n"
    else:
        for i, player in enumerate(top_players):
            medal = medals[i] if i < len(medals) else f"{i+1}."
            name = player["full_name"] or player["username"]
            text += (
                f"{medal} <b>{name}</b>\n"
                f"    💎 {player['rating_points']} ball | 🎮 {player['total_games']} o'yin | ⭐ Best: {player['best_score']}/5\n\n"
            )

    text += "━━━━━━━━━━━━━━━━━━━━━━"
    await callback.message.edit_text(text, reply_markup=back_kb())


# ════════════════════════════════════════
# 👤 PROFILE
# ════════════════════════════════════════
@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user:
        await callback.answer("Profil topilmadi!", show_alert=True)
        return

    accuracy = 0
    if user["total_questions"] > 0:
        accuracy = (user["total_correct"] / user["total_questions"]) * 100

    if user["rating_points"] >= 500:
        rank = "🌟 Grand Master"
    elif user["rating_points"] >= 200:
        rank = "💎 Expert"
    elif user["rating_points"] >= 100:
        rank = "🔥 Pro"
    elif user["rating_points"] >= 50:
        rank = "⚡ O'rta"
    else:
        rank = "🌱 Yangi"

    joined = user["joined_at"][:10] if user["joined_at"] else "Noma'lum"
    lang = "🇺🇿 O'zbek" if user["language"] == "uz" else "🇷🇺 Rus"
    notif = "✅ Yoqiq" if user["notification"] else "❌ O'chiq"

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>PROFILINGIZ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏷 <b>Ism:</b> {user['full_name']}\n"
        f"🆔 <b>Username:</b> @{user['username']}\n"
        f"📅 <b>Qo'shilgan:</b> {joined}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>STATISTIKA</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎮 Jami o'yinlar: <b>{user['total_games']}</b>\n"
        f"✅ To'g'ri javoblar: <b>{user['total_correct']}</b>\n"
        f"📝 Jami savollar: <b>{user['total_questions']}</b>\n"
        f"🎯 Aniqlik: <b>{accuracy:.1f}%</b>\n"
        f"⭐ Eng yaxshi: <b>{user['best_score']}/5</b>\n"
        f"💎 Rating ball: <b>{user['rating_points']}</b>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎖 <b>DARAJA:</b> {rank}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🌐 Til: {lang} | 🔔 Bildirishnoma: {notif}"
    )
    await callback.message.edit_text(text, reply_markup=back_kb())


# ════════════════════════════════════════
# ⚙️ SETTINGS
# ════════════════════════════════════════
@router.callback_query(F.data == "settings")
async def show_settings(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    if not user:
        return

    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚙️ <b>SOZLAMALAR</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Quyidagi sozlamalarni o'zgartiring:"
    )
    await callback.message.edit_text(text, reply_markup=settings_kb(user))


@router.callback_query(F.data == "toggle_notif")
async def toggle_notif(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    new_val = 0 if user["notification"] else 1
    await db.update_setting(callback.from_user.id, "notification", new_val)
    user = await db.get_user(callback.from_user.id)
    status = "yoqildi ✅" if new_val else "o'chirildi ❌"
    await callback.answer(f"Bildirishnoma {status}")
    await callback.message.edit_reply_markup(reply_markup=settings_kb(user))


@router.callback_query(F.data == "toggle_lang")
async def toggle_lang(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)
    new_lang = "ru" if user["language"] == "uz" else "uz"
    await db.update_setting(callback.from_user.id, "language", new_lang)
    user = await db.get_user(callback.from_user.id)
    lang_name = "Rus 🇷🇺" if new_lang == "ru" else "O'zbek 🇺🇿"
    await callback.answer(f"Til: {lang_name}")
    await callback.message.edit_reply_markup(reply_markup=settings_kb(user))


@router.callback_query(F.data == "reset_stats")
async def reset_stats_confirm(callback: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha, tozalasin", callback_data="confirm_reset"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="settings"),
        ]
    ])
    await callback.message.edit_text(
        "⚠️ <b>Diqqat!</b>\n\nBarcha statistikangiz o'chadi.\nDavom etasizmi?",
        reply_markup=kb
    )


@router.callback_query(F.data == "confirm_reset")
async def confirm_reset(callback: CallbackQuery):
    uid = callback.from_user.id
    async with aiosqlite.connect(DB_PATH) as db_conn:
        await db_conn.execute("""
            UPDATE users SET total_games=0, total_correct=0,
            total_questions=0, best_score=0, rating_points=0 WHERE user_id=?
        """, (uid,))
        await db_conn.execute("DELETE FROM game_history WHERE user_id=?", (uid,))
        await db_conn.commit()
    await callback.answer("✅ Statistika tozalandi!")
    user = await db.get_user(uid)
    text = (
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"⚙️ <b>SOZLAMALAR</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✅ Statistika muvaffaqiyatli tozalandi!\n\nQuyidagi sozlamalarni o'zgartiring:"
    )
    await callback.message.edit_text(text, reply_markup=settings_kb(user))


# ─────────────────────────────────────────────
# 🚀 MAIN
# ─────────────────────────────────────────────
async def main():
    await db.init()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    logger.info("🚀 Quiz Bot ishga tushmoqda...")
    await bot.delete_webhook(drop_pending_updates=True)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("Bot to'xtatildi.")


if __name__ == "__main__":
    asyncio.run(main())