
def test_some_entities(browser):
    context1 = browser.new_context()
    context2 = browser.new_context()

    try:
        page1_1 = context1.new_page()
        page1_2 = context1.new_page()
        page2_1 = context2.new_page()
        page2_2 = context2.new_page()

        page1_1.goto("https://www.example.com")
        page1_2.goto("https://www.google.com")
        page2_1.goto("https://www.wikipedia.org")
        page2_2.goto("https://www.yandex.ru")

    finally:
        context1.close()
        context2.close()