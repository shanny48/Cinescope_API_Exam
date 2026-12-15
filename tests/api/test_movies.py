import pytest

from utils.data_generator import DataGenerator


from models.movie_models import (
    CreateMovieRequest,
    MovieResponse,
    MoviesPageResponse,
)



def test_get_movies(api_manager):
    response = api_manager.movies_api.get_movies()

    page = MoviesPageResponse.model_validate(response.json())

    assert isinstance(page.movies, list)
    assert page.count >= 0
    assert page.page >= 1
    assert page.pageSize > 0

    print("Количество фильмов:", len(page.movies))
    print("Всего фильмов:", page.count)



def test_create_movie(authenticated_api_manager, movie_data):

    movie_request = CreateMovieRequest.model_validate(movie_data)


    response = authenticated_api_manager.movies_api.create_movie(
        movie_request
    )
    response_data = response.json()

    try:

        assert "id" in response_data
        assert response_data["name"] == movie_request.name
        assert response_data["price"] == movie_request.price

    finally:

        authenticated_api_manager.movies_api.delete_movie(
            response_data["id"]
        )




def test_get_movie_by_id(api_manager, created_movie):
    movie_id = created_movie["id"]

    response = api_manager.movies_api.get_movie_by_id(movie_id)

    # Проверка структуры ответа через Pydantic
    movie = MovieResponse.model_validate(response.json())

    # Проверка ожидаемых значений
    assert movie.id == movie_id
    assert movie.name == created_movie["name"]
    assert movie.price == created_movie["price"]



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


def test_delete_movie(authenticated_api_manager, movie_data):
    create_response = authenticated_api_manager.movies_api.create_movie(
        movie_data
    )
    created_movie = create_response.json()
    movie_id = created_movie["id"]

    delete_response = authenticated_api_manager.movies_api.delete_movie(
        movie_id
    )
    delete_data = delete_response.json()

    authenticated_api_manager.movies_api.get_movie_by_id(
        movie_id,
        expected_status=404,
    )

    assert delete_data["id"] == movie_id
    assert delete_data["name"] == movie_data["name"]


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


def test_get_nonexistent_movie(api_manager):
    api_manager.movies_api.get_movie_by_id(
        -1,
        expected_status=404,
    )


def test_create_movie_without_name(
    authenticated_api_manager,
    movie_data,
):
    movie_data.pop("name")

    authenticated_api_manager.movies_api.create_movie(
        movie_data,
        expected_status=400,
    )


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


def test_create_movie_without_permissions(
    common_user,
    movie_data,
):
    common_user.api.movies_api.create_movie(
        movie_data,
        expected_status=403,
    )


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