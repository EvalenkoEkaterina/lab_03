class CatalogError(Exception):
    pass
class InvalidRouteError(CatalogError):
    pass
class DuplicateIdError(CatalogError):
    pass
class RouteNotFoundError(CatalogError):
    pass
class UnsupportedVersionError(CatalogError):
    pass
class CorruptedFileError(CatalogError):
    pass