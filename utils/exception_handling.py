class ApplicationError(Exception):
    pass


class InvalidQuantity(ApplicationError):
    """For Negative quantity."""
    name = "InvalidQuantity"
    pass


class InvalidId(ApplicationError):
    """Raised when ID is not present or wrongly present in Data"""
    name = "InvalidId"
    pass


class InvalidAge(ApplicationError):
    """Raised when Age is not valid.""" 
    name = "InvalidAge"
    pass


class StorageError(ApplicationError):
    """For quantity above or lower than set limits"""
    name = "StorageError"
    pass


class InvalidStorageLogic(ApplicationError):
    """Raised when we are setting the max_capacity or reorder_level wrongly."""
    name = "InvalidStorageLogic"
    pass


class InvalidPriceLogic(ApplicationError):
    """Raised when Sale Price is Lower than or equal to Purchase Price."""
    name = "InvalidPriceLogic"
    pass


class InvalidPrice(ApplicationError):
    """Raised when Price entered is negaitve or Zero."""
    name = "InvalidPrice"
    pass

class PaymentError(ApplicationError):
    """Raised when payment method entered is not in the written list of Payment menthods in Satandards"""
    name = "PaymentError"
    pass

class InvalidProcessing(Exception):
    """Used for the developers level when there is logically any wrong input."""
    name = "InvalidProcessing"
    pass