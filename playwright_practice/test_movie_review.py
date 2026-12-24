import allure
import pytest
from playwright.sync_api import expect


@allure.epic("Тестирование UI")
@allure.feature("Отзывы")
@allure.story("Оставление отзыва под фильмом")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
class TestMovieReview:
    @allure.title("Пользователь оставляет отзыв под фильмом")
    def test_leave_review(self, login_page, movie_page):
        review_text = "Автотест оставил отзыв под фильмом"

        login_page.open()
        login_page.login(
            "nikolaevdmitriy@list.ru",
            "89969289815Jamal",
        )
        expect(login_page.page).to_have_url(
            "https://dev-cinescope.coconutqa.ru/"
        )

        movie_page.open()
        movie_page.leave_review(review_text)

        with allure.step("Проверить, что отзыв отображается на странице"):
            expect(
                movie_page.page.get_by_text(review_text)
            ).to_be_visible()