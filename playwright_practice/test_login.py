import allure
import pytest
from playwright.sync_api import expect


@allure.epic("Тестирование UI")
@allure.feature("Авторизация")
@pytest.mark.ui
class TestLogin:
    @allure.title("Успешная авторизация пользователя")
    def test_login(self, login_page):
        login_page.open()

        login_page.login(
            "nikolaevdmitriy@list.ru",
            "89969289815Jamal",
        )

        expect(
            login_page.page
        ).to_have_url("https://dev-cinescope.coconutqa.ru/")