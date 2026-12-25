import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class CinescopeMoviePage(BasePage):
    def __init__(self, page):
        super().__init__(page)

        self.review_input = (
            'textarea[placeholder="Написать отзыв"]'
        )
        self.submit_button = (
            'button:has-text("Отправить")'
        )

    def open(self, movie_id: int):
        movie_url = f"{self.home_url}movies/{movie_id}"
        self.open_url(movie_url)

    @allure.step("Оставить отзыв: {review_text}")
    def leave_review(self, review_text: str):
        self.enter_text(
            self.review_input,
            review_text,
        )
        self.click(self.submit_button)

    @allure.step("Проверить отображение отзыва: {review_text}")
    def should_have_review(self, review_text: str):
        review_card = self.page.locator(
            "div.rounded-xl"
        ).filter(
            has=self.page.locator(
                "p",
                has_text=review_text,
            )
        )

        expect(review_card).to_be_visible()