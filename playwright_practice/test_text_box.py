from playwright.sync_api import Page, expect


def test_text_box(page: Page):
    # Тестовые данные
    name = "Test QA"
    email = "test@example.com"
    current_address = "Phuket, Thailand"
    permanent_address = "Moscow, Russia"

    # Открываем страницу
    page.goto("https://demoqa.com/text-box")

    # Заполняем форму
    page.locator("#userName").fill(name)
    page.locator("#userEmail").fill(email)
    page.locator("#currentAddress").fill(current_address)
    page.locator("#permanentAddress").fill(permanent_address)

    # Проверяем значение поля до отправки
    expect(page.locator("#userName")).to_have_value(name)

    # Отправляем форму
    page.locator("#submit").click()

    # Проверяем результат отправки
    expect(page.locator("#output #name")).to_have_text(
        f"Name:{name}"
    )

    expect(page.locator("#output #email")).to_have_text(
        f"Email:{email}"
    )

    expect(page.locator("#output #currentAddress")).to_contain_text(
        current_address
    )

    expect(page.locator("#output #permanentAddress")).to_contain_text(
        permanent_address
    )