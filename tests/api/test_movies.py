import pytest
import allure

from models.movie_models import (
    CreateMovieRequest,
    MovieResponse,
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
    response = api_manager.movies_api.get_movies()

    page = MoviesPageResponse.model_validate(response.json())

    assert isinstance(page.movies, list)
    assert page.count >= 0
    assert page.page >= 1
    assert page.pageSize > 0

    print("Количество фильмов:", len(page.movies))
    print("Всего фильмов:", page.count)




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
    # 1. Проверяем, что фильма ещё нет в БД
    assert db_helper.get_movie_by_name(movie_data["name"]) is None

    movie_request = CreateMovieRequest.model_validate(movie_data)
    movie_id = None

    try:
        # 2. Создаём фильм через API
        response = authenticated_api_manager.movies_api.create_movie(
            movie_request
        )
        response_data = response.json()
        movie_id = response_data["id"]

        # Проверяем ответ API
        assert response_data["name"] == movie_request.name
        assert response_data["price"] == movie_request.price

        # 3. Проверяем, что фильм появился в БД
        movie_from_db = db_helper.get_movie_by_id(movie_id)

        assert movie_from_db is not None
        assert movie_from_db.name == movie_request.name
        assert movie_from_db.price == movie_request.price

    finally:
        # 4. Удаляем фильм через API
        if movie_id is not None:
            authenticated_api_manager.movies_api.delete_movie(
                movie_id
            )

    # 5. Проверяем, что фильма больше нет в БД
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

    response = api_manager.movies_api.get_movie_by_id(movie_id)

    # Проверка структуры ответа через Pydantic
    movie = MovieResponse.model_validate(response.json())

    # Проверка ожидаемых значений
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

    authenticated_api_manager.movies_api.update_movie(
        movie_id,
        update_data,
    )

    response = authenticated_api_manager.movies_api.get_movie_by_id(
        movie_id
    )
    response_data = response.json()

    assert response_data["id"] == movie_id
    assert response_data["name"] == update_data["name"]
    assert response_data["price"] == update_data["price"]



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
    # Создаём фильм через API
    create_response = authenticated_api_manager.movies_api.create_movie(
        movie_data
    )
    created_movie = create_response.json()
    movie_id = created_movie["id"]

    # Проверяем существование фильма в БД
    movie_from_db = db_helper.get_movie_by_id(movie_id)

    assert movie_from_db is not None, (
        f"Фильм с ID {movie_id} отсутствует в БД"
    )

    # Удаляем фильм через API
    delete_response = authenticated_api_manager.movies_api.delete_movie(
        movie_id
    )
    delete_data = delete_response.json()

    # Проверяем удаление через API
    authenticated_api_manager.movies_api.get_movie_by_id(
        movie_id,
        expected_status=404,
    )

    # Проверяем удаление из PostgreSQL
    assert db_helper.get_movie_by_id(movie_id) is None

    assert delete_data["id"] == movie_id
    assert delete_data["name"] == movie_data["name"]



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
    response = api_manager.movies_api.get_movies(
        params={"locations": location}
    )
    response_data = response.json()

    assert isinstance(response_data["movies"], list)
    assert all(
        movie["location"] == location
        for movie in response_data["movies"]
    )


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

@allure.epic("Cinescope")
@allure.feature("Movies API")
@allure.story("Права доступа")
@allure.title("Удаление фильма с ролью {user_fixture}")
@allure.severity(allure.severity_level.CRITICAL)
def test_delete_movie_by_role(
    request,
    user_fixture,
    expected_status,
    super_admin,
    movie_data,
):
    user = request.getfixturevalue(user_fixture)

    create_response = super_admin.api.movies_api.create_movie(
        movie_data
    )
    movie_id = create_response.json()["id"]

    user.api.movies_api.delete_movie(
        movie_id,
        expected_status=expected_status,
    )

    if expected_status != 200:
        super_admin.api.movies_api.delete_movie(movie_id)