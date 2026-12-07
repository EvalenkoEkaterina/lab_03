from .models import TransportRoute
from .exceptions import (
    InvalidRouteError,
    DuplicateIdError,
    RouteNotFoundError,
    UnsupportedVersionError,
    CorruptedFileError
)
import json 
from dataclasses import asdict

class RouteCatalog:
    """Хранит маршруты и поддерживает поиск, сохранение и загрузку."""
    FORMAT_VERSION = 2

    FIELDS_V1 = {
        "id", "name", "category",
        "year", "distance", "stops"
    }

    FIELDS_V2 = FIELDS_V1 | {"price"}

    def __init__(self):
        """Создаёт пустой каталог с индексом по категориям."""
        self._items = {}
        self._category_index = {}
    def add(self, route):
        """Добавляет маршрут в каталог и индекс категории.

        Args:
            route: Маршрут для добавления.

        Raises:
            InvalidRouteError: Передан объект другого типа.
            DuplicateIdError: Маршрут с таким идентификатором уже есть.
        """
        if type(route) is not TransportRoute:
            raise InvalidRouteError("Неверный тип объекта")
        if route.id in self._items:
            raise DuplicateIdError("Объект уже присутствует")
        self._items[route.id] = route
        if route.category not in self._category_index:
            self._category_index[route.category] = {}

        self._category_index[route.category][route.id] = None

    def get(self, item_id):
        """Находит маршрут по идентификатору.

        Args:
            item_id: Идентификатор маршрута.

        Returns:
            Найденный маршрут.

        Raises:
            RouteNotFoundError: Маршрут с таким идентификатором отсутствует.
        """
        if item_id in self._items:
            return self._items[item_id]
        else:
            raise RouteNotFoundError("Объект не найден по ключу")

    def remove(self, item_id):
        """Удаляет маршрут из каталога и индекса категории.

        Args:
            item_id: Идентификатор маршрута.

        Returns:
            Удалённый маршрут.

        Raises:
            RouteNotFoundError: Маршрут с таким идентификатором отсутствует.
        """
        if item_id not in self._items:
            raise RouteNotFoundError("Объект не найден по ключу")

        route = self._items.pop(item_id)
        del self._category_index[route.category][item_id]
        if not self._category_index[route.category]:
            del self._category_index[route.category]
        return route

    def find_by_category(self, category):
        """Ищет маршруты по точному названию категории.

        Args:
            category: Название категории.

        Returns:
            Список маршрутов этой категории в порядке добавления.
        """
        result = []

        for item_id in self._category_index.get(category, {}):
            result.append(self._items[item_id])

        return result

    def find_by_name(self, query):
        """Ищет маршруты по части названия без учёта регистра.

        Args:
            query: Подстрока для поиска.

        Returns:
            Список совпавших маршрутов в порядке добавления.
        """
        result = []

        for route in self._items.values():
            if query.casefold() in route.name.casefold():
                result.append(route)
        return result

    def __len__(self):
        """Возвращает количество маршрутов в каталоге."""
        return len(self._items)

    def __contains__(self, item_id):
        """Проверяет наличие маршрута по идентификатору.

        Args:
            item_id: Идентификатор маршрута.

        Returns:
            True, если маршрут есть в каталоге, иначе False.
        """
        return item_id in self._items

    def __iter__(self):
        """Возвращает итератор по маршрутам в порядке добавления."""
        return iter(self._items.values())

    def save(self, filename):
        """Сохраняет каталог в JSON-файл текущей версии формата.

        Args:
            filename: Путь к файлу для записи.

        Raises:
            OSError: Файл не удалось открыть или записать.
        """
        result = []

        for route in self._items.values():
            data = asdict(route)
            result.append(data)

        document = {
            "format_version": self.FORMAT_VERSION,
            "items": result
        }
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(document, file, ensure_ascii=False, indent=4)
    def _migrate(self, document):
        """Обновляет документ версии 1 до версии 2 на месте.

        Args:
            document: Документ с проверенной версией и списком маршрутов.

        Returns:
            Тот же документ с полем цены у маршрутов после миграции.

        Raises:
            CorruptedFileError: Запись маршрута имеет неверную структуру для версии 1.
        """
        version = document["format_version"]

        if version == 1:
            for data in document["items"]:
                if not isinstance(data, dict):
                    raise CorruptedFileError("Маршрут должен быть словарём")

                if set(data.keys()) != self.FIELDS_V1:
                    raise CorruptedFileError("Некорректная структура версии 1")

                data["price"] = None

            document["format_version"] = 2

        return document
    def load(self, filename):
        """Заменяет содержимое каталога после успешной загрузки JSON-файла.

        Args:
            filename: Путь к файлу для чтения.

        Raises:
            CorruptedFileError: Файл не читается или содержит некорректные данные.
            UnsupportedVersionError: Версия формата не поддерживается.
        """
        try:
            with open(filename, "r", encoding="utf-8") as file:
                document = json.load(file)

        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            raise CorruptedFileError("Не удалось прочитать файл")

        if not isinstance(document, dict):
            raise CorruptedFileError("Документ должен быть словарём")


        if "format_version" not in document:
            raise CorruptedFileError("Отсутствует версия формата")

        if type(document["format_version"]) is not int:
            raise CorruptedFileError("Версия должна быть целым числом")

        version = document["format_version"]
        if version not in (1, 2):
            raise UnsupportedVersionError("Неподдерживаемая версия")

        if "items" not in document:
            raise CorruptedFileError("Отсутствует список маршрутов")

        if type(document["items"]) is not list:
            raise CorruptedFileError("Маршруты должны храниться в списке")
        
        document = self._migrate(document)
        temp = RouteCatalog()
       

        try:
            for data in document["items"]:
                if not isinstance(data, dict):
                    raise CorruptedFileError("Маршрут должен быть словарём")

                if set(data.keys()) != self.FIELDS_V2:
                    raise CorruptedFileError("Некорректная структура версии 2")
                route = TransportRoute(**data)
                temp.add(route)

        except (InvalidRouteError, DuplicateIdError, TypeError):
            raise CorruptedFileError("Некорректные данные маршрутов")
    
        self._items = temp._items
        self._category_index = temp._category_index