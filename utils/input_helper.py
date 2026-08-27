from datetime import datetime


def get_positive_int(prompt: str, can_zero: bool=False) -> int:
    """Get a valid integer from the user."""
    while True:
        try:
            entered =  int(input(prompt))
            if can_zero and entered<0:
                print("Please enter a valid number (positive or zero).")
            elif (not can_zero) and entered<=0:
                print("Please enter a valid positive number")
            else:
                return entered
            
        except ValueError:
            print("Please enter a valid number.")


def get_positive_float(prompt: str, can_zero=False) -> float:
    """Get a valid float from the user."""
    while True:
        try:
            entered =  float(input(prompt))
            if can_zero and entered<0:
                print("Please enter a valid number (positive or zero).")
            elif (not can_zero) and (entered<=0):
                print("Please enter a valid positive number.")
            else:
                return entered
            
        except ValueError:
            print("Please enter a valid number.")


def get_choice(prompt: str, choices:list[str]):
    while True:
        entered_choice = input(prompt)

        if entered_choice.strip() in choices:
            return entered_choice.strip()
        elif not entered_choice.strip():
            return None
        else:
            print(f"Please enter from given choices : {choices}.")


def get_date_time() -> datetime:
    """Return the current date and time."""
    return datetime.now()


def get_string(prompt: str):
    while True:
        entered = input(prompt).strip()
        if not entered:
            print("Please enter some characters.")
        else:
            return entered