import pytest
from transport_catalog.models import TransportRoute
from transport_catalog.exceptions import InvalidRouteError
def test_valid_route():
    """Проверяет значения полей корректно созданного маршрута."""
    route = TransportRoute(
        "R001", "Центр", "Автобус", 2010, 13.5, 18
    )
    assert route.id == "R001"
    assert route.name == "Центр"
    assert route.category == "Автобус"
    assert route.year == 2010
    assert route.distance == 13.5
    assert route.stops == 18

def test_invalid_id():
    """Проверяет ошибку при пустом идентификаторе."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "", "Шелепиха", "Автобус", 2020, 20.1, 22
        )

def test_invalid_name():
    """Проверяет ошибку при пустом названии."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "M010", "", "Поезд", 2015, 320, 28
        )

def test_invalid_category():
    """Проверяет ошибку при недопустимой категории."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "R100", "Область", "Аатобус", 2019, 15, 15
        )

def test_invalid_year():
    """Проверяет ошибку при отрицательном годе открытия."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "M120", "Москва-Волгоград", "Поезд", -2024, 900, 40 
        )

def test_invalid_distance():
    """Проверяет ошибку при отрицательной протяжённости маршрута."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "K402", "Подольск", "Электричка", 2026, -80, 29
        )

@pytest.mark.parametrize("stops", [0, 1, -5, "девять", 2.5])
def test_invalid_stops(stops):
    """Проверяет ошибку при недопустимом числе остановок."""
    with pytest.raises(InvalidRouteError):
        TransportRoute(
            "L001", "Красногорск", "Трамвай", 2024, 32.9, stops
        )