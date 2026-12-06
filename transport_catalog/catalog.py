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
    FORMAT_VERSION = 2

    FIELDS_V1 = {
        "id", "name", "category",
        "year", "distance", "stops"
    }

    FIELDS_V2 = FIELDS_V1 | {"price"}

    def __init__(self):
        self._items = {}
        self._category_index = {}
    def add(self, route):
        if type(route) is not TransportRoute:
            raise InvalidRouteError("Неверный тип объекта")
        if route.id in self._items:
            raise DuplicateIdError("Объект уже присутствует")
        self._items[route.id] = route
        if route.category not in self._category_index:
            self._category_index[route.category] = {}

        self._category_index[route.category][route.id] = None

    def get(self, item_id):
        if item_id in self._items:
            return self._items[item_id]
        else:
            raise RouteNotFoundError("Объект не найден по ключу")

    def remove(self, item_id):
        if item_id not in self._items:
            raise RouteNotFoundError("Объект не найден по ключу")

        route = self._items.pop(item_id)
        del self._category_index[route.category][item_id]
        if not self._category_index[route.category]:
            del self._category_index[route.category]
        return route

    def find_by_category(self, category):
        result = []

        for item_id in self._category_index.get(category, {}):
            result.append(self._items[item_id])

        return result

    def find_by_name(self, query):
        result = []

        for route in self._items.values():
            if query.casefold() in route.name.casefold():
                result.append(route)
        return result

    def __len__(self):
        return len(self._items)

    def __contains__(self, item_id):
        return item_id in self._items

    def __iter__(self):
        return iter(self._items.values())

    def save(self, filename):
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