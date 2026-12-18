from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from aiogram.fsm.state import State, StatesGroup
from aiosqlite import Error
from database import db

router_fsm = Router()


class AddBook(StatesGroup):
    book_id = State()
    title = State()
    author = State()
    genre = State()


def format_book(book_id, title, author, genre):
    return (
        f"Номер книги: {book_id}\nНазвание: {title}\n"
        f"Автор: {author}\nЖанр: {genre}"
    )


async def read_text(message: Message):
    text = (message.text or "").strip()
    if not text or len(text) > 1000:
        await message.answer("Введите текст длиной от 1 до 1000 символов.")
        return None
    return text


@router_fsm.message(Command("add_book"))
async def start_fsm(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AddBook.book_id)
    await message.answer("Введите номер книги:")


@router_fsm.message(AddBook.book_id)
async def add_number(message: Message, state: FSMContext):
    number = (message.text or "").strip()
    if not number.isdecimal():
        await message.answer("Введите номер книги цифрами, например 12.")
        return
    if len(number) > 19 or int(number) > 9223372036854775807:
        await message.answer("Введите номер цифрами от 0 до 9223372036854775807.")
        return
    book_id = int(number)
    try:
        if await db.book_exists(book_id):
            await message.answer("Этот номер уже занят. Введите другой номер книги:")
            return
    except Error:
        await message.answer("Не удалось проверить номер. Введите его ещё раз.")
        return
    await state.update_data(book_id=book_id)
    await state.set_state(AddBook.title)
    await message.answer("Введите название книги:")


@router_fsm.message(AddBook.title)
async def add_title(message: Message, state: FSMContext):
    title = await read_text(message)
    if title:
        await state.update_data(title=title)
        await state.set_state(AddBook.author)
        await message.answer("Введите имя автора:")


@router_fsm.message(AddBook.author)
async def add_author(message: Message, state: FSMContext):
    author = await read_text(message)
    if author:
        await state.update_data(author=author)
        await state.set_state(AddBook.genre)
        await message.answer("Введите жанр книги:")


@router_fsm.message(AddBook.genre)
async def add_genre(message: Message, state: FSMContext):
    genre = await read_text(message)
    if not genre:
        return
    data = await state.get_data()
    book_id = data["book_id"]
    title = data["title"]
    author = data["author"]
    try:
        saved = await db.add_book_db(book_id, title, author, genre)
    except Error:
        await message.answer("Не удалось сохранить книгу. Отправьте жанр ещё раз.")
        return
    await state.clear()
    if not saved:
        await state.set_state(AddBook.book_id)
        await message.answer("Этот номер уже занят. Введите другой номер книги:")
        return
    await message.answer("Книга добавлена!\n" + format_book(book_id, title, author, genre))
