class ApplicationError(Exception):
    pass


class InvalidQuantity(ApplicationError):
    """For Negaitve quantity."""
    pass


class InvalidId(ApplicationError):
    """Raised when ID is not present or wrongly present in Data"""
    pass


class InvalidAge(ApplicationError):
    pass


class StorageError(ApplicationError):
    """For quantity above or lower than set limits"""
    pass


class InvalidStorageLogic(ApplicationError):
    """Raised when we are setting a the max_capacity or reorder_level wrongly."""
    pass


class InvalidPricelogic(ApplicationError):
    """Raised when Sale Price is Lower than or equal to Purchase Price."""
    pass


class InvalidPrice(ApplicationError):
    """Raised when Price entered is negaitve or Zero."""
    pass

class PaymentError(ApplicationError):
    """Raised when payment method entered is not in the written list of Payment menthods in Satandards"""
    pass