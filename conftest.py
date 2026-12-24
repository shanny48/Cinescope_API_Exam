import pytest
import requests
from utils.tools import Tools
from pages.login_page import CinescopeLoginPage
from clients.api_manager import ApiManager
from resources.user_creds import SuperAdminCreds
from entities.user import User
from constants.roles import Roles
from sqlalchemy.orm import Session
from db_requester.db_client import get_db_session
from db_requester.db_helpers import DBHelper
from utils.data_generator import DataGenerator
from playwright.sync_api import Page
from pages.register_page import CinescopeRegisterPage
from pages.movie_page import CinescopeMoviePage


@pytest.fixture(scope="session")
def session():
    http_session = requests.Session()

    yield http_session

    http_session.close()


@pytest.fixture(scope="session")
def api_manager(session):
    return ApiManager(session)



@pytest.fixture(scope="session")
def authenticated_api_manager(api_manager):
    admin_data = {
        "email": SuperAdminCreds.USERNAME,
        "password": SuperAdminCreds.PASSWORD,
    }

    api_manager.auth_api.authenticate(admin_data)

    return api_manager


@pytest.fixture
def movie_data():
    return DataGenerator.generate_movie_data()


@pytest.fixture
def created_movie(authenticated_api_manager, movie_data):
    response = authenticated_api_manager.movies_api.create_movie(
        movie_data
    )

    movie = response.json()

    yield movie

    authenticated_api_manager.movies_api.delete_movie(
        movie["id"]
    )




@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        http_session = requests.Session()
        api_manager = ApiManager(http_session)

        user_pool.append(api_manager)

        return api_manager

    yield _create_user_session

    for user in user_pool:
        user.close_session()



@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        [Roles.SUPER_ADMIN.value],
        new_session
    )

    login_data = {
        "email": SuperAdminCreds.USERNAME,
        "password": SuperAdminCreds.PASSWORD,
    }

    super_admin.api.auth_api.authenticate(login_data)

    return super_admin



@pytest.fixture
def test_user():
    password = DataGenerator.generate_random_password()

    return {
        "email": DataGenerator.generate_random_email(),
        "fullName": DataGenerator.generate_random_name(),
        "password": password,
        "passwordRepeat": password,
        "roles": [Roles.USER.value],
    }


@pytest.fixture
def creation_user_data(test_user):
    updated_data = test_user.copy()

    updated_data.update({
        "verified": True,
        "banned": False,
    })

    return updated_data




@pytest.fixture
def common_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    user_data = creation_user_data.copy()
    user_data["roles"] = [Roles.USER.value]

    common_user = User(
        user_data["email"],
        user_data["password"],
        [Roles.USER.value],
        new_session
    )

    super_admin.api.user_api.create_user(user_data)

    login_data = {
        "email": user_data["email"],
        "password": user_data["password"],
    }

    common_user.api.auth_api.authenticate(login_data)

    return common_user



@pytest.fixture
def admin_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    admin_data = creation_user_data.copy()
    admin_data["roles"] = [Roles.ADMIN.value]

    admin_user = User(
        admin_data["email"],
        admin_data["password"],
        [Roles.ADMIN.value],
        new_session
    )

    super_admin.api.user_api.create_user(admin_data)

    login_data = {
        "email": admin_data["email"],
        "password": admin_data["password"],
    }

    admin_user.api.auth_api.authenticate(login_data)

    return admin_user


@pytest.fixture(scope="module")
def db_session() -> Session:
    """
    Создаёт сессию для работы с базой данных.
    После завершения модуля тестов закрывает её.
    """
    session = get_db_session()
    yield session
    session.close()



@pytest.fixture(scope="function")
def db_helper(db_session) -> DBHelper:
    """
    Фикстура для экземпляра хелпера.
    """
    db_helper = DBHelper(db_session)
    return db_helper



@pytest.fixture(scope="function")
def created_test_user(db_helper):
    """
    Создаёт тестового пользователя в БД
    и удаляет его после завершения теста.
    """
    user = db_helper.create_test_user(
        DataGenerator.generate_user_data()
    )

    try:
        yield user
    finally:
        # Cleanup после теста
        if db_helper.get_user_by_id(user.id):
            db_helper.delete_user(user)


DEFAULT_UI_TIMEOUT = 30000


@pytest.fixture(scope="session")
def browser(playwright):
    browser = playwright.chromium.launch(headless=False)
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser):
    context = browser.new_context()

    context.tracing.start(
        screenshots=True,
        snapshots=True,
        sources=True,
    )

    context.set_default_timeout(DEFAULT_UI_TIMEOUT)

    yield context

    log_name = f"trace_{Tools.get_timestamp()}.zip"
    trace_path = Tools.files_dir(
        "playwright_trace",
        log_name,
    )

    context.tracing.stop(path=trace_path)
    context.close()


@pytest.fixture(scope="function")
def page(context):
    page = context.new_page()
    yield page
    page.close()

@pytest.fixture
def login_page(page):
    return CinescopeLoginPage(page)

@pytest.fixture
def movie_page(page):
    return CinescopeMoviePage(page)

@pytest.fixture
def register_page(page: Page) -> CinescopeRegisterPage:
    register_page = CinescopeRegisterPage(page)
    register_page.open()
    return register_page