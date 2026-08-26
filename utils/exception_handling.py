class InvalidQuantity(Exception):
    """For Negaitve quantity."""
    pass


class InvalidId(Exception):
    """Raised when ID is not present or wrongly present in Data"""
    pass


class InvalidAge(Exception):
    pass


class StorageError(Exception):
    """For quantity above or lower than set limits"""
    pass


class InvalidStorageLogic(Exception):
    """Raised when we are setting a the max_capacity or reorder_level wrongly."""
    pass


class InvalidPricelogic(Exception):
    """Raised when Sale Price is Lower than or equal to Purchase Price."""
    pass


class InvalidPrice(Exception):
    """Raised when Price entered is negaitve or Zero."""
    pass

class PaymentError(Exception):
    """Raised when payment method entered is not in the written list of Payment menthods in Satandards"""
    pass