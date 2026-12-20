from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=False,
        slow_mo=500
    )

    # Создаём два независимых контекста
    context_1 = browser.new_context()
    context_2 = browser.new_context()

    # Создаём по одной странице в каждом контексте
    page_1 = context_1.new_page()
    page_2 = context_2.new_page()

    # Открываем разные сайты
    page_1.goto("https://demoqa.com/")
    page_2.goto("https://example.com/")

    context_1.add_cookies([
        {
            "name": "test_user",
            "value": "admin",
            "url": "https://demoqa.com"
        }
    ])

    print("Cookies context_1:", context_1.cookies())
    print("Cookies context_2:", context_2.cookies())

    # Выводим заголовки обеих страниц
    print("Заголовок первой страницы:", page_1.title())
    print("Заголовок второй страницы:", page_2.title())

    # Оставляем браузер открытым
    input("Нажми Enter, чтобы закрыть браузер...")

    # Закрываем контексты и браузер
    context_1.close()
    context_2.close()
    browser.close()