import requests

import pytest

@pytest.mark.skip(reason="Учебный тест зависит от внешнего worldclockapi")
# 1. Проверка реального внешнего API
def test_worldclockapi():
    response = requests.get(
        "http://worldclockapi.com/api/json/utc/now",
        timeout=10,
    )

    assert response.status_code == 200
    assert "currentDateTime" in response.json()


# 2. Получение времени от внешнего API
def get_worldclockap_time():
    response = requests.get(
        "http://worldclockapi.com/api/json/utc/now",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["currentDateTime"]


# 3. Тест с Mock
def test_what_is_today_by_mock(mocker):
    mocker.patch(
        f"{__name__}.get_worldclockap_time",
        return_value="2025-01-01T00:00Z",
    )

    current_date_time = get_worldclockap_time()

    response = requests.post(
        "http://127.0.0.1:16002/what_is_today",
        json={"currentDateTime": current_date_time},
        timeout=10,
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Новый год"


# 4. Заглушка Stub
def stub_get_worldclockap_time():
    return "2025-05-09T00:00Z"


# 5. Тест со Stub через monkeypatch
def test_what_is_today_by_stub(monkeypatch):
    monkeypatch.setattr(
        f"{__name__}.get_worldclockap_time",
        stub_get_worldclockap_time,
    )

    current_date_time = get_worldclockap_time()

    response = requests.post(
        "http://127.0.0.1:16002/what_is_today",
        json={"currentDateTime": current_date_time},
        timeout=10,
    )

    assert response.status_code == 200
    assert response.json()["message"] == "День Победы"


# 6. Настройка WireMock
def setup_wiremock_worldclock():
    mapping = {
        "request": {
            "method": "GET",
            "url": "/wire/mock/api/json/utc/now",
        },
        "response": {
            "status": 200,
            "jsonBody": {
                "currentDateTime": "2025-03-08T00:00Z"
            },
        },
    }

    response = requests.post(
        "http://localhost:8080/__admin/mappings",
        json=mapping,
        timeout=10,
    )

    assert response.status_code == 201


# 7. Тест с WireMock
def test_what_is_today_by_wiremock():
    setup_wiremock_worldclock()

    clock_response = requests.get(
        "http://localhost:8080/wire/mock/api/json/utc/now",
        timeout=10,
    )

    assert clock_response.status_code == 200

    current_date_time = clock_response.json()["currentDateTime"]

    holiday_response = requests.post(
        "http://127.0.0.1:16002/what_is_today",
        json={"currentDateTime": current_date_time},
        timeout=10,
    )

    assert holiday_response.status_code == 200
    assert (
        holiday_response.json()["message"]
        == "Международный женский день"
    )


def test_what_is_today_by_fakeapi():
    # Получаем дату от нашего FakeAPI
    clock_response = requests.get(
        "http://127.0.0.1:16001/fake/worldclockapi/api/json/utc/now",
        timeout=10,
    )

    assert clock_response.status_code == 200

    current_date_time = clock_response.json()["currentDateTime"]

    # Передаём дату в TodayIsHoliday
    holiday_response = requests.post(
        "http://127.0.0.1:16002/what_is_today",
        json={"currentDateTime": current_date_time},
        timeout=10,
    )

    assert holiday_response.status_code == 200

    # Проверяем ответ нашего сервиса
    assert "message" in holiday_response.json()
