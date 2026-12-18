import pytest
import allure

from models.movie_models import (
    CreateMovieRequest,
    MovieResponse,
    FindOneMovieResponse,
    MoviesPageResponse,
)

from utils.data_generator import DataGenerator





@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Получение списка фильмов")
@allure.title("Получение списка фильмов с проверкой Pydantic")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
def test_get_movies(api_manager):
    with allure.step("Получаем список фильмов через GET /movies"):
        response = api_manager.movies_api.get_movies()

    with allure.step("Проверяем структуру ответа через Pydantic"):
        page = MoviesPageResponse.model_validate(response.json())

    with allure.step("Проверяем параметры пагинации"):
        assert isinstance(page.movies, list)
        assert page.count >= 0
        assert page.page >= 1
        assert page.pageSize > 0





@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Создание фильма")
@allure.title("Создание фильма с проверкой данных в PostgreSQL")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
def test_create_movie(
    authenticated_api_manager,
    movie_data,
    db_helper,
):
    movie_request = CreateMovieRequest.model_validate(movie_data)
    movie_id = None

    with allure.step("Проверяем отсутствие фильма в PostgreSQL"):
        assert db_helper.get_movie_by_name(movie_data["name"]) is None

    try:
        with allure.step("Создаём фильм через POST /movies"):
            response = authenticated_api_manager.movies_api.create_movie(
                movie_request
            )
            response_data = response.json()
            movie_id = response_data["id"]

        with allure.step("Проверяем структуру ответа через Pydantic"):
            created_movie = MovieResponse.model_validate(response_data)

        with allure.step("Проверяем ID, название и цену фильма"):
            assert created_movie.id == movie_id
            assert created_movie.name == movie_request.name
            assert created_movie.price == movie_request.price

        with allure.step("Проверяем создание фильма в PostgreSQL"):
            movie_from_db = db_helper.get_movie_by_id(movie_id)

            assert movie_from_db is not None
            assert movie_from_db.name == movie_request.name
            assert movie_from_db.price == movie_request.price

    finally:
        if movie_id is not None:
            with allure.step("Удаляем тестовый фильм через API"):
                authenticated_api_manager.movies_api.delete_movie(
                    movie_id
                )

    if movie_id is not None:
        with allure.step("Проверяем удаление фильма из PostgreSQL"):
            assert db_helper.get_movie_by_id(movie_id) is None




@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Получение фильма по ID")
@allure.title("Получение фильма по ID с проверкой Pydantic")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
def test_get_movie_by_id(api_manager, created_movie):
    movie_id = created_movie["id"]

    with allure.step(f"Получаем фильм по ID {movie_id}"):
        response = api_manager.movies_api.get_movie_by_id(movie_id)

    with allure.step("Проверяем структуру ответа через Pydantic"):
        movie = FindOneMovieResponse.model_validate(response.json())

    with allure.step("Проверяем ID, название и цену фильма"):
        assert movie.id == movie_id
        assert movie.name == created_movie["name"]
        assert movie.price == created_movie["price"]




@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Редактирование фильма")
@allure.title("Обновление фильма через PATCH /movies/{id}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
def test_update_movie(authenticated_api_manager, created_movie):
    movie_id = created_movie["id"]
    update_data = DataGenerator.generate_movie_data()

    with allure.step(f"Обновляем фильм {movie_id} через PATCH"):
        authenticated_api_manager.movies_api.update_movie(
            movie_id,
            update_data,
        )

    with allure.step("Получаем обновлённый фильм через GET"):
        response = authenticated_api_manager.movies_api.get_movie_by_id(
            movie_id
        )

    with allure.step("Валидируем ответ через Pydantic"):
        movie = FindOneMovieResponse.model_validate(response.json())

    with allure.step("Проверяем ID, название и цену"):
        assert movie.id == movie_id
        assert movie.name == update_data["name"]
        assert movie.price == update_data["price"]




@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Удаление фильма")
@allure.title("Удаление фильма с проверкой PostgreSQL")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
def test_delete_movie(
    authenticated_api_manager,
    movie_data,
    db_helper,
):
    movie_id = None

    try:
        with allure.step("Создаём тестовый фильм через POST /movies"):
            create_response = authenticated_api_manager.movies_api.create_movie(
                movie_data
            )
            created_movie = create_response.json()
            movie_id = created_movie["id"]

        with allure.step("Проверяем наличие фильма в PostgreSQL"):
            movie_from_db = db_helper.get_movie_by_id(movie_id)
            assert movie_from_db is not None, (
                f"Фильм с ID {movie_id} отсутствует в БД"
            )

        with allure.step("Удаляем фильм через DELETE /movies/{id}"):
            delete_response = authenticated_api_manager.movies_api.delete_movie(
                movie_id
            )
            delete_data = delete_response.json()

        with allure.step("Проверяем ответ DELETE"):
            assert delete_data["id"] == movie_id
            assert delete_data["name"] == movie_data["name"]

        with allure.step("Проверяем, что GET по ID возвращает 404"):
            authenticated_api_manager.movies_api.get_movie_by_id(
                movie_id,
                expected_status=404,
            )

        with allure.step("Проверяем отсутствие фильма в PostgreSQL"):
            assert db_helper.get_movie_by_id(movie_id) is None

    finally:
        if movie_id is not None:
            # Если фильм ещё существует после ошибки теста,
            # удаляем его, чтобы не оставлять тестовые данные.
            if db_helper.get_movie_by_id(movie_id) is not None:
                with allure.step("Очищаем тестовые данные"):
                    authenticated_api_manager.movies_api.delete_movie(
                        movie_id
                    )




@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Фильтрация фильмов")
@allure.title("Фильтрация фильмов по локации {location}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.regression
@pytest.mark.parametrize(
    "location",
    ["MSK", "SPB"],
)
def test_filter_movies_by_location(api_manager, location):
    with allure.step(f"Получаем фильмы с фильтром {location}"):
        response = api_manager.movies_api.get_movies(
            params={"locations": location}
        )

    with allure.step("Валидируем страницу через Pydantic"):
        page = MoviesPageResponse.model_validate(response.json())

    with allure.step(f"Проверяем локацию {location} у всех фильмов"):
        assert isinstance(page.movies, list)
        assert all(
            movie.location == location
            for movie in page.movies
        )



@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Права доступа")
@allure.title("Удаление фильма с ролью {user_fixture}")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.parametrize(
    "user_fixture,expected_status",
    [
        ("super_admin", 200),
        ("admin_user", 403),
        ("common_user", 403),
    ],
    ids=["SUPER_ADMIN", "ADMIN", "USER"],
)

def test_delete_movie_by_role(
    request,
    user_fixture,
    expected_status,
    super_admin,
    movie_data,
):
    with allure.step(f"Получаем пользователя с ролью {user_fixture}"):
        user = request.getfixturevalue(user_fixture)

    movie_id = None
    deleted = False

    try:
        with allure.step("Создаём фильм от имени SUPER_ADMIN"):
            create_response = super_admin.api.movies_api.create_movie(
                movie_data
            )
            movie_id = create_response.json()["id"]

        with allure.step(
            f"Удаляем фильм от имени {user_fixture}, ожидаем HTTP {expected_status}"
        ):
            user.api.movies_api.delete_movie(
                movie_id,
                expected_status=expected_status,
            )
            deleted = expected_status == 200

    finally:
        if movie_id is not None and not deleted:
            with allure.step("Удаляем тестовый фильм от имени SUPER_ADMIN"):
                super_admin.api.movies_api.delete_movie(movie_id)
