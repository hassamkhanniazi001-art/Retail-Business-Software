from datetime import datetime


def get_int(prompt: str) -> int:
    """Get a valid integer from the user."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def get_float(prompt: str) -> float:
    """Get a valid float from the user."""
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


def get_date_time() -> datetime:
    """Return the current date and time."""
    return datetime.now()

#TODO: Have to add other functions like
# get_pos_int, get_float, get_pos_float and so on