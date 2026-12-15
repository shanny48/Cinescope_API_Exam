
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from resources.db_creds import MoviesDbCreds

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker


# Создаём строку подключения
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=MoviesDbCreds.USERNAME,
    password=MoviesDbCreds.PASSWORD,
    host=MoviesDbCreds.HOST,
    port=int(MoviesDbCreds.PORT),
    database=MoviesDbCreds.DATABASE_NAME,
)

# Создаём движок SQLAlchemy
engine = create_engine(connection_url)


def sdl_alchemy_SQL():
    query = """
        SELECT id, email, full_name, verified
        FROM public.users
        WHERE id = :user_id;
    """

    user_id = "3a172562-e05d-4768-82dd-a098d8e7bbb3"

    with engine.connect() as connection:
        result = connection.execute(
            text(query),
            {"user_id": user_id}
        )

        for row in result:
            print(row)



def sdl_alchemy_ORM():
    # Базовый класс для моделей
    Base = declarative_base()

    # Модель таблицы users
    class User(Base):
        __tablename__ = "users"

        id = Column(String, primary_key=True)
        email = Column(String)
        full_name = Column(String)
        password = Column(String)
        created_at = Column(DateTime)
        updated_at = Column(DateTime)
        verified = Column(Boolean)
        banned = Column(Boolean)
        roles = Column(String)

    # Создаём сессию
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        user_id = "3a172562-e05d-4768-82dd-a098d8e7bbb3"

        # Выполняем запрос через ORM
        user = session.query(User).filter(
            User.id == user_id
        ).first()

        if user:
            print("ID:", user.id)
            print("Email:", user.email)
            print("Full Name:", user.full_name)
            print("Verified:", user.verified)
            print("Banned:", user.banned)
            print("Roles:", user.roles)
        else:
            print("Пользователь не найден")

    finally:
        session.close()


if __name__ == "__main__":
    sdl_alchemy_ORM()
