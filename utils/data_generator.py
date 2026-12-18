from faker import Faker
import random

import datetime
from uuid import uuid4


class DataGenerator:
    faker = Faker()



    @staticmethod
    def generate_random_int(length: int = 10) -> int:
        """Генерирует случайное число указанной длины."""
        return random.randint(
            10 ** (length - 1),
            10 ** length - 1
        )


    @classmethod
    def generate_random_email(cls):
        return cls.faker.unique.email()

    @classmethod
    def generate_random_name(cls):
        return cls.faker.name()

    @classmethod
    def generate_random_password(cls):
        return f"Test{cls.faker.random_int(min=10000, max=99999)}Q"

    @classmethod
    def generate_movie_data(cls):
        return {
            "name": f"{cls.faker.word().capitalize()}-{cls.faker.uuid4()[:8]}",
            "imageUrl": cls.faker.image_url(),
            "price": random.randint(100, 900),
            "description": cls.faker.sentence(),
            "location": random.choice(["MSK", "SPB"]),
            "published": True,
            "genreId": 1,
        }


    @staticmethod
    def generate_user_data() -> dict:
        """Генерирует данные тестового пользователя для БД."""

        return {
            "id": str(uuid4()),
            "email": DataGenerator.generate_random_email(),
            "full_name": DataGenerator.generate_random_name(),
            "password": DataGenerator.generate_random_password(),
            "created_at": datetime.datetime.now(),
            "updated_at": datetime.datetime.now(),
            "verified": False,
            "banned": False,
            "roles": "{USER}",
        }
