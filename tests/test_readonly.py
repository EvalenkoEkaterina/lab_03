import pytest

from transport_catalog.models import TransportRoute
from transport_catalog.catalog import RouteCatalog
from transport_catalog.readonly import ReadOnlyCatalog

def test_readonly_access():
    """Проверяет операции чтения через представление каталога."""
    catalog = RouteCatalog()

    route = TransportRoute(
        "A001", "Остафьево", "Автобус", 2021, 17.8, 8
    )

    catalog.add(route)
    view = ReadOnlyCatalog(catalog)

    assert view.get("A001") == route
    assert len(view) == 1
    assert "A001" in view
    assert list(view) == [route]
    assert view.find_by_category("Автобус") == [route]
    assert view.find_by_name("остафьево") == [route]

def test_readonly_no_modification():
    """Проверяет, что представление не позволяет изменить каталог."""
    catalog = RouteCatalog()
    view = ReadOnlyCatalog(catalog)
    route = TransportRoute(
        "A001", "Остафьево", "Автобус", 2021, 17.8, 8
    )
    with pytest.raises(AttributeError):
        view.add(route)
    with pytest.raises(AttributeError):
        view.remove("A001")
    with pytest.raises(AttributeError):
        view.load("routes.json")

    assert len(catalog) == 0

def test_readonly_updates():
    """Проверяет, что представление отражает добавление и удаление маршрутов."""
    catalog = RouteCatalog()
    view = ReadOnlyCatalog(catalog)
    assert len(view) == 0

    route = TransportRoute(
        "A001", "Остафьево", "Автобус", 2021, 17.8, 8
    )
    catalog.add(route)

    assert len(view) == 1
    assert view.get("A001") == route
    catalog.remove("A001")
    assert len(view) == 0
    assert "A001" not in view