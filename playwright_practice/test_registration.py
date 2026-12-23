
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import Page, expect


def test_user_registration(page: Page):
    # Тестовые данные
    name = "Иван Иванов"
    email = f"qatest{uuid4().hex[:10]}@gmail.com"
    password = "QaSecure2026"

    # Открываем страницу регистрации
    page.goto("https://dev-cinescope.coconutqa.ru/register")

    # Заполняем форму
    page.locator(
        '[data-qa-id="register_full_name_input"]'
    ).fill(name)

    page.locator(
        '[data-qa-id="register_email_input"]'
    ).fill(email)

    page.locator(
        '[data-qa-id="register_password_input"]'
    ).fill(password)

    page.locator(
        '[data-qa-id="register_password_repeat_input"]'
    ).fill(password)

    # Проверяем значения полей
    expect(
        page.locator('[data-qa-id="register_full_name_input"]')
    ).to_have_value(name)

    expect(
        page.locator('[data-qa-id="register_email_input"]')
    ).to_have_value(email)

    expect(
        page.locator('[data-qa-id="register_password_input"]')
    ).to_have_value(password)

    expect(
        page.locator('[data-qa-id="register_password_repeat_input"]')
    ).to_have_value(password)

    register_button = page.get_by_role(
        "button",
        name="Зарегистрироваться"
    )

    try:
        # Проверяем готовность формы
        expect(register_button).to_be_enabled(timeout=5000)

        # Нажимаем кнопку и ожидаем ответ POST /register
        with page.expect_response(
            lambda response: (
                response.request.method == "POST"
                and response.url.split("?")[0].endswith("/register")
            ),
            timeout=15000
        ) as response_info:
            register_button.click()

        response = response_info.value

        print("\n=== ОТВЕТ СЕРВЕРА РЕГИСТРАЦИИ ===")
        print("POST URL:", response.url)
        print("POST STATUS:", response.status)
        print("POST RESPONSE:", response.text())

        # При ошибке сервера тест должен упасть
        assert response.status == 201, (
            f"Ожидали HTTP 201, получили {response.status}. "
            f"Ответ: {response.text()}"
        )

        user = response.json()

        assert user["id"], "Сервер не вернул ID пользователя"
        assert user["email"] == email, "Email созданного пользователя не совпадает"
        assert "USER" in user["roles"], "Пользователю не назначена роль USER"

        expect(page).to_have_url(
            "https://dev-cinescope.coconutqa.ru/login",
            timeout=10000
        )

    except Exception:
        print("\n=== ДИАГНОСТИКА ===")
        print("Текущий URL:", page.url)
        print("Кнопка активна:", register_button.is_enabled())
        print("Текст формы:", page.locator("form").inner_text())

        # Сохраняем скриншот при ошибке
        screenshot_path = Path(
            "playwright_practice/screenshots/registration_error.png"
        )
        screenshot_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        page.screenshot(
            path=str(screenshot_path),
            full_page=True
        )

        raise
