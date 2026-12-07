import pytest
import json
from transport_catalog.models import TransportRoute
from transport_catalog.catalog import RouteCatalog
from transport_catalog.exceptions import (
    InvalidRouteError,
    DuplicateIdError,
    RouteNotFoundError,
    UnsupportedVersionError,
    CorruptedFileError
)

def test_add():
    """Проверяет добавление маршрута и его доступность по идентификатору."""
    catalog = RouteCatalog()
    route = TransportRoute("R003", "Центр", "Автобус", 2008, 13, 14
    )
    catalog.add(route)

    assert len(catalog) == 1
    assert "R003" in catalog
    assert catalog.get("R003") == route

def test_duplicate_id():
    """Проверяет, что повторный идентификатор вызывает ошибку и размер каталога сохраняется."""
    catalog = RouteCatalog()

    route = TransportRoute(
        "R003", "Область", "Автобус", 2010, 13.5, 18
    )

    catalog.add(route)
    with pytest.raises(DuplicateIdError):
        catalog.add(route)
    assert len(catalog) == 1

def test_get():
    """Проверяет получение добавленного маршрута по идентификатору."""
    catalog = RouteCatalog()
    route = TransportRoute(
        "N900", "Марьино", "Троллейбус", 2017, 24.5, 16
    )
    catalog.add(route)
    assert catalog.get("N900") == route

def test_get_not_found():
    """Проверяет ошибку при запросе отсутствующего маршрута."""
    catalog = RouteCatalog()
    route = TransportRoute(
            "M000", "Марьино", "Троллейбус", 2017, 24.5, 16
        )
    with pytest.raises(RouteNotFoundError):
        catalog.get("M000")

def test_remove():
    """Проверяет удаление маршрута и возвращаемый объект."""
    catalog = RouteCatalog()
    route = TransportRoute(
            "A890", "Минск", "Поезд", 2017, 1003.9, 13
        )
    catalog.add(route)
    assert catalog.remove("A890") == route
    assert len(catalog) == 0
    assert "A890" not in catalog

def test_remove_not_found():
    """Проверяет ошибку при удалении отсутствующего маршрута."""
    catalog = RouteCatalog()
    route = TransportRoute(
        "N300", "Люблино", "Троллейбус", 2019, 21.3, 24
    )
    with pytest.raises(RouteNotFoundError):
        catalog.remove("N300")

@pytest.fixture
def filled_catalog():
    """Создаёт каталог с четырьмя маршрутами трёх категорий."""
    catalog = RouteCatalog()

    route1 = TransportRoute(
        "A001", "Остафьево", "Автобус", 2021, 17.8,8
    )
    route2 = TransportRoute(
        "B010", "Академическая", "Троллейбус", 2025, 22.2, 21
    )
    route3 = TransportRoute(
        "C002", "Серпухов", "Электричка", 2024, 150, 46
    )

    route4 = TransportRoute(
            "C032", "Серпухов", "Электричка", 2024, 150, 46
        )
    catalog.add(route1)
    catalog.add(route2)
    catalog.add(route3)
    catalog.add(route4)

    return catalog

def test_find_by_category(filled_catalog):
    """Проверяет поиск маршрутов по категории."""
    result = filled_catalog.find_by_category("Автобус")

    assert len(result) == 1
    assert result[0].id == "A001"

def test_find_by_category_empty(filled_catalog):
    """Проверяет пустой результат поиска по отсутствующей категории."""
    result = filled_catalog.find_by_category("Трамвай")
    assert len(result) == 0

def test_find_by_name(filled_catalog):
    """Проверяет поиск по части названия маршрута."""
    result = filled_catalog.find_by_name("пухов")

    assert len(result) == 2
    assert result[0].id == "C002"
    assert result[1].id == "C032"

def test_find_by_name_ignore_case(filled_catalog):
    """Проверяет поиск по названию без учёта регистра."""
    result = filled_catalog.find_by_name("сеРпухОв")
    assert len(result) == 2
    assert result[0].id == "C002"
    assert result[1].id == "C032"
  
def test_find_by_name_empty(filled_catalog):
    """Проверяет пустой результат поиска по названию без совпадений."""
    result = filled_catalog.find_by_name("Сокол")
    assert len(result) == 0

def test_len(filled_catalog):
    """Проверяет количество маршрутов в каталоге."""
    assert len(filled_catalog) == 4

def test_contains(filled_catalog):
    """Проверяет наличие маршрута по идентификатору через оператор in."""
    assert "A001" in filled_catalog

def test_iter(filled_catalog):
    """Проверяет обход маршрутов в порядке добавления."""
    ids = []
    for route in filled_catalog:
        ids.append(route.id)
    assert ids[0] == "A001"
    assert ids[1] == "B010"
    assert ids[2] == "C002"
    assert ids[3] == "C032"

def test_contains_not_found(filled_catalog):
    """Проверяет отсутствие неизвестного идентификатора в каталоге."""
    assert "X999" not in filled_catalog

def test_save(filled_catalog, tmp_path):
    """Проверяет структуру сохранённого JSON и наличие поля цены."""
    filename = tmp_path / "routes.json"
    filled_catalog.save(filename)
    assert filename.exists()
    with open(filename, "r", encoding="utf-8") as file:
        document = json.load(file)
    assert document["format_version"] == 2
    assert len(document["items"] ) == 4
    assert document["items"][0]["id"] == "A001"
    assert "price" in document["items"][0]

def test_save_load(filled_catalog, tmp_path):
    """Проверяет сохранение маршрутов и их порядка после загрузки."""
    filename = tmp_path / "routes.json"
    filled_catalog.save(filename)
    new_catalog = RouteCatalog()
    new_catalog.load(filename)
    assert list(new_catalog) == list(filled_catalog)


def test_corrupted_file(tmp_path):
    """Проверяет ошибку при загрузке некорректного JSON."""
    filename = tmp_path / "broken.json"
    filename.write_text("Некорректный JSON", encoding="utf-8")
    catalog = RouteCatalog()
    with pytest.raises(CorruptedFileError):
        catalog.load(filename)

def test_unsupported_version(tmp_path):
    """Проверяет ошибку при загрузке неподдерживаемой версии формата."""
    filename = tmp_path / "routes.json"
    document = {
        "format_version": 999,
        "items": []
    }
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(document, file)
    catalog = RouteCatalog()
    with pytest.raises(UnsupportedVersionError):
        catalog.load(filename)


def test_atomic_load(filled_catalog, tmp_path):
    """Проверяет сохранность каталога при ошибке загрузки."""
    filename = tmp_path / "broken_routes.json"
    old_routes = list(filled_catalog)
    document = {
        "format_version": 1,
        "items": [
            {
                "id": "X001",
                "name": "Парк",
                "category": "Автобус",
                "year": 2020,
                "distance": 15,
                "stops": 10
            },
            {
                "id": "X002",
                "name": "Сокол",
                "category": "Трамвай",
                "year": 2022,
                "distance": -20,
                "stops": 15
            }
        ]
    }

    with open(filename, "w", encoding="utf-8") as file:
            json.dump(document, file)
    with pytest.raises(CorruptedFileError):
        filled_catalog.load(filename)
    assert list(filled_catalog) == old_routes


def test_search_independence(filled_catalog):
    """Проверяет, что очистка результатов поиска не влияет на каталог."""
    result = filled_catalog.find_by_category("Электричка")

    result.clear()

    assert result == []
    assert len(filled_catalog) == 4
    assert len(filled_catalog.find_by_category("Электричка")) == 2

def test_migration(tmp_path):
    """Проверяет перенос данных из версии 1 в версию 2 с добавлением поля цены."""
    filename = tmp_path / "old_routes.json"

    document = {
        "format_version": 1,
        "items": [
            {
                "id": "A001",
                "name": "Остафьево",
                "category": "Автобус",
                "year": 2021,
                "distance": 17.8,
                "stops": 8
            }
        ]
    }

    # Создаём файл старой версии
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(document, file)

    # Загружаем файл с автоматической миграцией
    catalog = RouteCatalog()
    catalog.load(filename)

    # Проверяем сохранность данных
    assert len(catalog) == 1

    route = catalog.get("A001")

    assert route.name == "Остафьево"
    assert route.category == "Автобус"
    assert route.year == 2021
    assert route.distance == 17.8
    assert route.stops == 8
    assert route.price is None

    # Сохраняем каталог после миграции
    catalog.save(filename)

    # Проверяем новую версию файла
    with open(filename, "r", encoding="utf-8") as file:
        new_document = json.load(file)

    assert new_document["format_version"] == 2
    assert "price" in new_document["items"][0]
    assert new_document["items"][0]["price"] is None

def test_category_index_add():
    """Проверяет обновление индекса категорий при добавлении маршрутов."""
    catalog = RouteCatalog()

    route1 = TransportRoute(
        "A001", "Остафьево", "Автобус", 2021, 17.8, 8
    )
    route2 = TransportRoute(
        "A002", "Подольск", "Автобус", 2024, 25.5, 12
    )

    catalog.add(route1)
    catalog.add(route2)

    assert catalog._category_index["Автобус"] == {
        "A001": None,
        "A002": None
    }

    assert catalog.find_by_category("Автобус") == [route1, route2]

def test_category_index_remove(filled_catalog):
    """Проверяет удаление маршрута и опустевшей категории из индекса."""
    filled_catalog.remove("C002")

    assert "C002" not in filled_catalog._category_index["Электричка"]
    assert "C032" in filled_catalog._category_index["Электричка"]

    filled_catalog.remove("C032")

    assert "Электричка" not in filled_catalog._category_index
    assert filled_catalog.find_by_category("Электричка") == []


def test_category_index_load(filled_catalog, tmp_path):
    """Проверяет восстановление индекса категорий после загрузки."""
    filename = tmp_path / "routes.json"

    filled_catalog.save(filename)

    new_catalog = RouteCatalog()
    new_catalog.load(filename)

    assert new_catalog._category_index == filled_catalog._category_index

    assert new_catalog.find_by_category("Электричка") == (
        filled_catalog.find_by_category("Электричка")
    )