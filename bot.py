import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)
from storage import save_gift, set_viewer

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

pending: dict[int, list] = {}


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет! Отправь мне фото или видео с подписью. "
        "Потом напиши /done и выбери, для кого этот набор.\n"
        "Команда /links — получить ссылки для друзей."
    )


@dp.message(F.photo)
async def on_photo(message: Message):
    uid = message.from_user.id
    pending.setdefault(uid, []).append(
        {
            "type": "photo",
            "file_id": message.photo[-1].file_id,
            "caption": message.caption or "",
        }
    )
    await message.answer(
        f"Добавлено фото #{len(pending[uid])}. "
        "Ещё фото/видео или /done чтобы закончить."
    )


@dp.message(F.video)
async def on_video(message: Message):
    uid = message.from_user.id
    pending.setdefault(uid, []).append(
        {
            "type": "video",
            "file_id": message.video.file_id,
            "caption": message.caption or "",
        }
    )
    await message.answer(
        f"Добавлено видео #{len(pending[uid])}. "
        "Ещё фото/видео или /done чтобы закончить."
    )


@dp.message(Command("done"))
async def done(message: Message):
    uid = message.from_user.id
    if uid not in pending or not pending[uid]:
        await message.answer("Нет фото или видео. Отправь хотя бы одно.")
        return
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Для друга B", callback_data="save:forB")],
            [InlineKeyboardButton(text="Для друга C", callback_data="save:forC")],
        ]
    )
    await message.answer("Для кого этот набор?", reply_markup=kb)


@dp.callback_query(F.data.startswith("save:"))
async def on_save(callback):
    recipient = callback.data.split(":")[1]
    uid = callback.from_user.id
    items = pending.pop(uid, [])
    save_gift(recipient, items)
    await callback.message.answer(
        f"Сохранено для {recipient}. Отправь /links чтобы получить ссылки."
    )
    await callback.answer()


@dp.message(Command("links"))
async def links(message: Message):
    if not WEBAPP_URL:
        await message.answer(
            "WEBAPP_URL не настроен. Добавь переменную окружения WEBAPP_URL."
        )
        return
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Открыть для B",
                    web_app=WebAppInfo(url=f"{WEBAPP_URL}?startapp=forB"),
                )
            ],
            [
                InlineKeyboardButton(
                    text="Открыть для C",
                    web_app=WebAppInfo(url=f"{WEBAPP_URL}?startapp=forC"),
                )
            ],
        ]
    )
    await message.answer("Ссылки для друзей:", reply_markup=kb)


@dp.message(Command("setviewer"))
async def setviewer(message: Message):
    """Использование: /setviewer forB 123456789"""
    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("Использование: /setviewer forB 123456789")
        return
    recipient, viewer_id = parts[1], parts[2]
    set_viewer(recipient, viewer_id)
    await message.answer(f"Готово: {recipient} теперь может смотреть только {viewer_id}.")
