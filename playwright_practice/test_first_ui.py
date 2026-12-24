from playwright.sync_api import sync_playwright
import time


def test_some_entities():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        context1 = browser.new_context()
        context2 = browser.new_context()

        page1_1 = context1.new_page()
        page1_2 = context1.new_page()

        page2_1 = context2.new_page()
        page2_2 = context2.new_page()

        page1_1.goto("https://www.example.com")
        page1_2.goto("https://www.google.com")
        page2_1.goto("https://www.wikipedia.org")
        page2_2.goto("https://www.yandex.ru")

        time.sleep(10)

        page1_1.close()
        page1_2.close()
        page2_1.close()
        page2_2.close()

        context1.close()
        context2.close()

        browser.close()