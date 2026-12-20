from uuid import uuid4

from playwright.sync_api import Page, expect


def test_registration_password_mismatch(page: Page):
    # Тестовые данные
    name = "Иван Иванов"
    email = f"qatest{uuid4().hex[:10]}@gmail.com"
    password = "QaSecure2026"
    wrong_password = "QaSecure2027"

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
    ).fill(wrong_password)

    # Убираем фокус с поля для запуска валидации
    page.locator(
        '[data-qa-id="register_password_repeat_input"]'
    ).press("Tab")

    register_button = page.get_by_role(
        "button",
        name="Зарегистрироваться"
    )

    # Проверяем, что регистрация недоступна
    register_button.click()

    print("Текст формы:", page.locator("form").inner_text())

    # Проверяем сообщение валидации
    expect(
        page.get_by_text("Пароли не совпадают", exact=False)
    ).to_be_visible()

    # Проверяем, что остались на странице регистрации
    expect(page).to_have_url(
        "https://dev-cinescope.coconutqa.ru/register"
    )