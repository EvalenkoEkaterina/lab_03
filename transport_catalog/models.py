import math
from dataclasses import dataclass
from .exceptions import InvalidRouteError



@dataclass(frozen=True)
class TransportRoute:
    ALLOWED_CATEGORIES = {
    "Автобус",
    "Трамвай",
    "Троллейбус",
    "Метро",
    "Электричка",
    "Поезд" 
    }
    id: str
    name: str
    category: str
    year: int
    distance: float
    stops: int
    price: float | None = None

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidRouteError("ID должен быть непустой строкой")

        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidRouteError("Название должно быть непустой строкой")

        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidRouteError("Категория должна быть непустой строкой")
        if self.category not in self.ALLOWED_CATEGORIES:
            raise InvalidRouteError("Недопустимая категория транспорта")
        if type(self.year) is not int or self.year <= 0:
            raise InvalidRouteError("Некорректный год открытия")

        if (
            type(self.distance) not in (int, float)
            or self.distance <= 0
            or (type(self.distance) is float and not math.isfinite(self.distance))
        ):
            raise InvalidRouteError("Некорректная дистанция")

        if type(self.stops) is not int or self.stops < 2:
            raise InvalidRouteError("Некорректное число остановок")
        if self.price is not None:
            if (
                type(self.price) not in (int, float)
                or self.price < 0
                or (
                    type(self.price) is float
                    and not math.isfinite(self.price)
                )
            ):      
                raise InvalidRouteError("Некорректная стоимость проезда")