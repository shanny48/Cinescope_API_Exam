import allure

from pages.base_page import BasePage


class CinescopeMoviePage(BasePage):
    def __init__(self, page):
        super().__init__(page)

        self.url = f"{self.home_url}movies/28412"
        self.review_input = 'textarea[placeholder="Написать отзыв"]'
        self.submit_button = 'button:has-text("Отправить")'

    def open(self):
        self.open_url(self.url)

    @allure.step("Оставить отзыв: {review_text}")
    def leave_review(self, review_text: str):
        self.enter_text(self.review_input, review_text)
        self.click(self.submit_button)