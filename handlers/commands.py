from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from aiosqlite import Error
from database import db
from handlers.fsm_add_book import format_book

router_commands = Router()


@router_commands.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Добро пожаловать в «Каталог книг»!\n"
        "/add_book — добавить книгу\n"
        "/books — посмотреть каталог"
    )


@router_commands.message(Command("books"))
async def show_books(message: Message):
    try:
        books = await db.get_books_db()
    except Error:
        await message.answer("Не удалось открыть каталог. Повторите /books позже.")
        return
    if not books:
        await message.answer("Каталог пока пуст.")
        return
    for book_id, title, author, genre in books:
        await message.answer(format_book(book_id, title, author, genre))
