import allure
import pytest

@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Негативные сценарии")
@allure.title("Получение несуществующего фильма возвращает 404")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
@pytest.mark.regression
def test_get_nonexistent_movie(api_manager):
    api_manager.movies_api.get_movie_by_id(
        -1,
        expected_status=404,
    )

@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Негативные сценарии создания")
@allure.title("Создание фильма без name возвращает 400")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
@pytest.mark.regression
def test_create_movie_without_name(
    authenticated_api_manager,
    movie_data,
):
    movie_data.pop("name")

    authenticated_api_manager.movies_api.create_movie(
        movie_data,
        expected_status=400,
    )


@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Негативные сценарии создания")
@allure.title("Повторное создание фильма возвращает 409")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.negative
@pytest.mark.regression
def test_create_duplicate_movie(
    authenticated_api_manager,
    movie_data,
):
    first_response = authenticated_api_manager.movies_api.create_movie(
        movie_data
    )
    created_movie = first_response.json()

    try:
        authenticated_api_manager.movies_api.create_movie(
            movie_data,
            expected_status=409,
        )
    finally:
        authenticated_api_manager.movies_api.delete_movie(
            created_movie["id"]
        )


@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Права доступа")
@allure.title("Пользователь USER не может создавать фильмы")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.negative
@pytest.mark.regression
def test_create_movie_without_permissions(
    common_user,
    movie_data,
):
    common_user.api.movies_api.create_movie(
        movie_data,
        expected_status=403,
    )