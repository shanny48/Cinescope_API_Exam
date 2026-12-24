import allure
import pytest
from playwright.sync_api import expect


@allure.epic("Тестирование UI")
@allure.feature("Отзывы")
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
        print("URL:", movie_page.page.url)
        print("TITLE:", movie_page.page.title())
        print("TEXTAREA COUNT:", movie_page.page.locator("textarea").count())
        print(
            "REVIEW INPUT COUNT:",
            movie_page.page.locator(
                'textarea[placeholder="Написать отзыв"]'
            ).count()
        )
        print(
            "PAGE TEXT:",
            movie_page.page.locator("body").inner_text()[:1000]
        )
        movie_page.leave_review(review_text)

        expect(
            movie_page.page.get_by_text(review_text)
        ).to_be_visible()