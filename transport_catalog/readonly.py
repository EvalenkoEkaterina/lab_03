class ReadOnlyCatalog:
    def __init__(self, catalog):
        self._catalog = catalog

    def get(self, item_id):
        return self._catalog.get(item_id)

    def find_by_category(self, category):
        return self._catalog.find_by_category(category)

    def find_by_name(self, query):
        return self._catalog.find_by_name(query)

    def __len__(self):
        return len(self._catalog)

    def __iter__(self):
        return iter(self._catalog)

    def __contains__(self, item_id):
        return item_id in self._catalog