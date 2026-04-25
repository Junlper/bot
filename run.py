import asyncio
import aiosqlite
import logging

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import F

from config import TOKEN

# ---------- Логирование ----------
logging.basicConfig(level=logging.INFO)

# ---------- База данных ----------
DB_NAME = "bot.db"

async def init_db():
    db = await aiosqlite.connect(DB_NAME)
    await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            language TEXT DEFAULT 'ru'
        )
    """)
    await db.commit()
    await db.close()
    print("База данных инициализирована")

async def get_db():
    return await aiosqlite.connect(DB_NAME)

session = AiohttpSession(timeout=30)
bot = Bot(token=TOKEN, session=session)
dp = Dispatcher()
router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    if message.from_user is None:
        return
    
    user_id = message.from_user.id
    
    db = await get_db()
    
    user_exists = await db.execute_fetchall(
        "SELECT user_id FROM users WHERE user_id=?", (user_id,)
    )
    
    if not user_exists:
        await db.execute(
            "INSERT INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        await db.commit()
        print(f"Создан новый пользователь: {user_id}")
    
    await db.close()


@router.message(Command('menu'))
async def cmd_menu(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Противник", callback_data="enemy"),
                InlineKeyboardButton(text="Прогресс", callback_data="progress")
            ],
            [
                InlineKeyboardButton(text="Настройки", callback_data="settings")
            ]
        ]
    )
    
    await message.answer("Меню:", reply_markup=keyboard)


@router.callback_query(F.data == "enemy")
async def on_enemy(callback: CallbackQuery):
    await callback.answer()

@router.callback_query(F.data == "progress")
async def on_progress(callback: CallbackQuery):
    await callback.answer()

@router.callback_query(F.data == "settings")
async def on_settings(callback: CallbackQuery):
    await callback.answer()


async def main():
    await init_db()
    dp.include_router(router)
    print("Бот запущен")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
