
import psycopg2
from psycopg2.extras import DictCursor

from resources.db_creds import MoviesDbCreds



from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker


def connect_to_postgres():
    connection = None
    cursor = None

    try:
        connection = psycopg2.connect(
            host=MoviesDbCreds.HOST,
            port=MoviesDbCreds.PORT,
            dbname=MoviesDbCreds.DATABASE_NAME,
            user=MoviesDbCreds.USERNAME,
            password=MoviesDbCreds.PASSWORD,
            connect_timeout=10,
        )

        print("Подключение к PostgreSQL успешно!")

        cursor = connection.cursor(cursor_factory=DictCursor)

        cursor.execute("""
            SELECT id, name, price
            FROM public.movies
            WHERE id = %s;
        """, (8972,))

        movie = cursor.fetchone()

        if movie:
            print("ID:", movie["id"])
            print("Название:", movie["name"])
            print("Цена:", movie["price"])
        else:
            print("Фильм не найден")

    except psycopg2.Error as error:
        print("Ошибка PostgreSQL:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
            print("Соединение закрыто")


def test_rollback():
    connection = psycopg2.connect(
        host=MoviesDbCreds.HOST,
        port=MoviesDbCreds.PORT,
        dbname=MoviesDbCreds.DATABASE_NAME,
        user=MoviesDbCreds.USERNAME,
        password=MoviesDbCreds.PASSWORD,
        connect_timeout=10,
    )

    try:
        with connection.cursor() as cursor:

            # Создаём временную таблицу
            cursor.execute("""
                CREATE TEMP TABLE test_transactions (
                    id INTEGER,
                    name TEXT
                )
            """)
            connection.commit()

            # 1. INSERT — добавляем запись
            cursor.execute("""
                INSERT INTO test_transactions (id, name)
                VALUES (1, 'Test Movie')
            """)

            cursor.execute("SELECT * FROM test_transactions")
            print("После INSERT:", cursor.fetchall())

            # Сохраняем INSERT
            connection.commit()

            # 2. UPDATE — изменяем запись
            cursor.execute("""
                UPDATE test_transactions
                SET name = 'Updated Movie'
                WHERE id = 1
            """)

            cursor.execute("SELECT * FROM test_transactions")
            print("После UPDATE:", cursor.fetchall())

            # Отменяем UPDATE
            connection.rollback()

            cursor.execute("SELECT * FROM test_transactions")
            print("После rollback UPDATE:", cursor.fetchall())

            # 3. DELETE — удаляем запись
            cursor.execute("""
                DELETE FROM test_transactions
                WHERE id = 1
            """)

            cursor.execute("SELECT * FROM test_transactions")
            print("После DELETE:", cursor.fetchall())

            # Отменяем DELETE
            connection.rollback()

            cursor.execute("SELECT * FROM test_transactions")
            print("После rollback DELETE:", cursor.fetchall())

    finally:
        connection.close()


# Настройки берём из существующего MoviesDbCreds
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=MoviesDbCreds.USERNAME,
    password=MoviesDbCreds.PASSWORD,
    host=MoviesDbCreds.HOST,
    port=int(MoviesDbCreds.PORT),
    database=MoviesDbCreds.DATABASE_NAME,
)

# Движок для работы с PostgreSQL
engine = create_engine(connection_url, echo=False)

# Фабрика сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db_session():
    """Создаёт новую сессию БД."""
    return SessionLocal()


if __name__ == "__main__":
    test_rollback()
