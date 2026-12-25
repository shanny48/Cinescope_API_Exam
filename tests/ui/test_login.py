import allure
import pytest

from resources.user_creds import SuperAdminCreds


@allure.epic("Тестирование UI")
@allure.feature("Авторизация")
@allure.story("Успешная авторизация")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
class TestLogin:
    @allure.title("Успешная авторизация пользователя")
    def test_login(self, login_page):
        login_page.open()

        response = login_page.login(
            SuperAdminCreds.USERNAME,
            SuperAdminCreds.PASSWORD,
        )

        with allure.step("Проверить успешный ответ авторизации"):
            assert response.status == 201, (
                f"Ожидался статус 201, получен {response.status}"
            )

            response_data = response.json()
            expected_keys = {"user", "accessToken", "refreshToken"}

            assert expected_keys.issubset(response_data.keys()), (
                "В ответе авторизации отсутствуют обязательные поля"
            )