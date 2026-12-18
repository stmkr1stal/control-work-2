import aiosqlite

from database import queries

path_db = "database/db.sqlite3"


async def init_db():
    async with aiosqlite.connect(path_db) as conn:
        await conn.execute(queries.table_books)
        await conn.execute(queries.table_books_detail)
        await conn.commit()


async def add_book_db(book_id, title, author, genre):
    async with aiosqlite.connect(path_db) as conn:
        await conn.execute(queries.enable_foreign_keys)
        try:
            cursor = await conn.execute(queries.insert_book, (book_id, title, author))
            if cursor.rowcount == 0:
                await conn.rollback()
                return False
            await conn.execute(queries.insert_detail, (book_id, genre))
            await conn.commit()
        except aiosqlite.Error:
            await conn.rollback()
            raise
    return True


async def get_books_db():
    async with aiosqlite.connect(path_db) as conn:
        cursor = await conn.execute(queries.get_books)
        return await cursor.fetchall()


async def book_exists(book_id):
    async with aiosqlite.connect(path_db) as conn:
        cursor = await conn.execute(queries.find_book, (book_id,))
        book = await cursor.fetchone()
        return book is not None
