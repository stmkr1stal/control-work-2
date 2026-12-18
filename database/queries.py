table_books = """
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL UNIQUE,
        title TEXT NOT NULL,
        author TEXT NOT NULL
    )
"""

table_books_detail = """
    CREATE TABLE IF NOT EXISTS books_detail (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL UNIQUE REFERENCES books(book_id),
        genre TEXT NOT NULL
    )
"""

enable_foreign_keys = "PRAGMA foreign_keys = ON"

insert_book = """
    INSERT INTO books (book_id, title, author) VALUES (?, ?, ?)
    ON CONFLICT(book_id) DO NOTHING
"""
insert_detail = "INSERT INTO books_detail (book_id, genre) VALUES (?, ?)"

get_books = """
    SELECT books.book_id, books.title, books.author, books_detail.genre
    FROM books
    INNER JOIN books_detail ON books.book_id = books_detail.book_id
    ORDER BY books.id
"""

find_book = "SELECT book_id FROM books WHERE book_id = ?"
