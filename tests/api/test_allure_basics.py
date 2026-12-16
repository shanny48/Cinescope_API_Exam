
import allure


@allure.title("Проверка сложения двух чисел")
@allure.description("Проверяем корректность математических операций")
def test_addition():
    with allure.step("Проверяем сумму 2 + 2"):
        assert 2 + 2 == 4

    with allure.step("Проверяем сумму 3 + 2"):
        assert 3 + 2 == 5


@allure.step("Проверка сложения чисел {a} и {b}")
def check_addition(a, b, expected):
    with allure.step(f"Сложение {a} и {b}"):
        result = a + b

    with allure.step(f"Проверка результата {result} == {expected}"):
        assert result == expected


@allure.title("Проверка сложения через отдельную функцию")
def test_addition_with_steps():
    check_addition(2, 2, 4)
    check_addition(3, 5, 8)



@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Создание фильма")
@allure.title("Проверка группировки теста в Allure")
def test_allure_grouping():
    with allure.step("Проверяем тестовую операцию"):
        assert 2 + 2 == 4


@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Проверка метаданных")
@allure.title("Тест с тегами и вложениями")
@allure.tag("smoke", "regression")
@allure.label("owner", "QA Team")
@allure.link(
    "https://github.com/shanny48/Cinescope_API_Exam/pull/1",
    name="Cinescope PR"
)
def test_allure_metadata():
    with allure.step("Подготавливаем тестовые данные"):
        movie = {"name": "Test Movie", "price": 500}

    with allure.step("Прикрепляем данные к отчёту"):
        allure.attach(
            str(movie),
            name="Movie test data",
            attachment_type=allure.attachment_type.TEXT
        )

    with allure.step("Проверяем данные фильма"):
        assert movie["name"] == "Test Movie"
        assert movie["price"] == 500

from pytest_check import check


@allure.title("Проверка нескольких полей через Soft asserts")
def test_soft_asserts():
    user = {
        "email": "test@example.com",
        "fullName": "Anna",
        "banned": False,
    }

    with allure.step("Проверяем данные пользователя"):
        check.equal(user["email"], "test@example.com", "Email не совпадает")
        check.equal(user["fullName"], "Anna", "Имя не совпадает")
        check.is_false(user["banned"], "Пользователь не должен быть заблокирован")



import random
import pytest


@allure.title("Учебный пример автоматических перезапусков")
@pytest.mark.skip(reason="Демонстрационный тест Retry")
@pytest.mark.flaky(reruns=3)
def test_with_retries():
    with allure.step("Проверяем ответ нестабильного сервиса"):
        assert False, "Сервис временно недоступен"
