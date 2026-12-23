from playwright.sync_api import Page, expect
import pytest


@pytest.fixture
def example_page(page: Page):
    page.goto("https://example.com/")
    yield page
    print("Страница использована, фикстура завершена")
def test_open_example(example_page: Page):
    expect(example_page).to_have_title(
        "Example Domain",
        timeout=3000
    )