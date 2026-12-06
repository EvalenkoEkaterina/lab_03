from transport_catalog.models import TransportRoute
from transport_catalog.catalog import RouteCatalog
from transport_catalog.exceptions import (
    CatalogError,
    DuplicateIdError
)
from transport_catalog.readonly import ReadOnlyCatalog
import uuid

def show_menu():
    print("\nКАТАЛОГ ТРАНСПОРТНЫХ МАРШРУТОВ ")
    print("1. Добавить маршрут вручную")
    print("2. Найти маршрут по ID")
    print("3. Удалить маршрут")
    print("4. Поиск по категории")
    print("5. Поиск по названию")
    print("6. Показать все маршруты")
    print("7. Количество маршрутов")
    print("8. Проверить существование ID")
    print("9. Сохранить каталог в JSON")
    print("10. Загрузить каталог из JSON")
    print("11. Добавить маршруты из JSON")
    print("12. Режим только для чтения")
    print("0. Выход")

def add_route(catalog):
    item_id = input("Введите ID (Enter — автоматически): ").strip()
    if not item_id:
        item_id = uuid.uuid4().hex[:4]
        while item_id in catalog:
            item_id = uuid.uuid4().hex[:4]
    elif item_id in catalog:
        raise DuplicateIdError("Такой ID уже существует")

    name = input("Введите название: ").strip()
    print("Доступные категории:")
    print(", ".join(sorted(TransportRoute.ALLOWED_CATEGORIES)))

    category = input("Введите категорию: ").strip()
    year = int(input("Введите год: "))
    distance = float(input("Введите расстояние (км): "))
    stops = int(input("Введите количество остановок: "))
    price_input = input("Введите стоимость (Enter — пропустить): ").strip()

    if price_input:
        price = float(price_input)
    else:
        price = None
    route = TransportRoute(
        item_id, name, category,
        year, distance, stops, price
    )

    catalog.add(route)

    print(f"Маршрут успешно добавлен. ID: {item_id}")


def import_routes(catalog):
    filename = input("Введите путь к JSON-файлу: ").strip()

    temp = RouteCatalog()
    temp.load(filename)

    for route in temp:
        if route.id in catalog:
            raise DuplicateIdError(
                f"Маршрут с ID {route.id} уже существует"
            )
    for route in temp:
        catalog.add(route)
    print(f"Добавлено маршрутов: {len(temp)}")

def readonly_menu(catalog):
    view = ReadOnlyCatalog(catalog)

    while True:
        print("\nРЕЖИМ ТОЛЬКО ДЛЯ ЧТЕНИЯ")
        print("1. Найти маршрут по ID")
        print("2. Поиск по категории")
        print("3. Поиск по названию")
        print("4. Показать все маршруты")
        print("5. Количество маршрутов")
        print("6. Проверить существование ID")
        print("0. Вернуться в основное меню")

        choice = input("Выберите действие: ").strip()
        try:
            if choice == "1":
                item_id = input("Введите ID: ").strip()
                print(view.get(item_id))

            elif choice == "2":
                category = input("Введите категорию: ").strip()
                result = view.find_by_category(category)

                if result:
                    for route in result:
                        print(route)
                else:
                    print("Маршруты не найдены")

            elif choice == "3":
                query = input("Введите название: ").strip()
                result = view.find_by_name(query)

                if result:
                    for route in result:
                        print(route)
                else:
                    print("Маршруты не найдены")

            elif choice == "4":
                if len(view) == 0:
                    print("Каталог пуст")
                else:
                    for route in view:
                        print(route)

            elif choice == "5":
                print(f"Количество маршрутов: {len(view)}")

            elif choice == "6":
                item_id = input("Введите ID: ").strip()

                if item_id in view:
                    print("Маршрут существует")
                else:
                    print("Маршрут не найден")

            elif choice == "0":
                break

            else:
                print("Неизвестная команда")
        except CatalogError as error:
            print(f"Ошибка каталога: {error}")

def main():
    catalog = RouteCatalog()
    while True:
        show_menu()
        choice = input("Выберите действие: ").strip()

        try:
            if choice == "1":
                add_route(catalog)

            elif choice == "2":
                item_id = input("Введите ID: ").strip()
                print(catalog.get(item_id))

            elif choice == "3":
                item_id = input("Введите ID: ").strip()
                catalog.remove(item_id)
                print("Маршрут успешно удалён")

            elif choice == "4":
                category = input("Введите категорию: ").strip()
                result = catalog.find_by_category(category)
                if result:
                    for route in result:
                        print(route)
                else:
                    print("Маршруты не найдены")

            elif choice == "5":
                query = input("Введите название: ").strip()
                result = catalog.find_by_name(query)

                if result:
                    for route in result:
                        print(route)
                else:
                    print("Маршруты не найдены")

            elif choice == "6":
                if len(catalog) == 0:
                    print("Каталог пуст")
                else:
                    for route in catalog:
                        print(route)

            elif choice == "7":
                print(f"Количество маршрутов: {len(catalog)}")

            elif choice == "8":
                item_id = input("Введите ID: ").strip()

                if item_id in catalog:
                    print("Маршрут существует")
                else:
                    print("Маршрут не найден")

            elif choice == "9":
                filename = input("Введите имя JSON-файла: ").strip()
                catalog.save(filename)
                print("Каталог успешно сохранён")

            elif choice == "10":
                filename = input("Введите путь к JSON-файлу: ").strip()
                catalog.load(filename)
                print("Каталог успешно загружен")

            elif choice == "11":
                import_routes(catalog)

            elif choice == "12":
                readonly_menu(catalog)

            elif choice == "0":
                print("Программа завершена")
                break

            else:
                print("Неизвестная команда")

        except CatalogError as error:
            print(f"Ошибка каталога: {error}")

        except ValueError:
            print("Ошибка: некорректный ввод числа")

        except OSError as error:
            print(f"Ошибка работы с файлом: {error}")


if __name__ == "__main__":
    main()