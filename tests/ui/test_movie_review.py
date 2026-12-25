from uuid import uuid4

import allure
import pytest


@allure.epic("Тестирование UI")
@allure.feature("Отзывы")
@allure.story("Оставление отзыва под фильмом")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
class TestMovieReview:
    @allure.title("Пользователь оставляет отзыв под фильмом")
    def test_leave_review(
        self,
        authenticated_login_page,
        movie_page,
        existing_movie_id,
    ):
        review_text = (
            f"Автотест оставил отзыв {uuid4().hex[:8]}"
        )

        movie_page.open(existing_movie_id)
        movie_page.leave_review(review_text)
        movie_page.should_have_review(review_text)