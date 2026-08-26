from typing import TypedDict

class NewItemsinfo(TypedDict):
    product_name :str
    category :str
    sale_price : float
    purchase_price:float
    quantity : int
    max_capacity : int
    reorder_level : int
    payment_method : str


class OldItemsInfo(TypedDict):
    quantity : int
    purchase_price : float
    sale_price : float
    payment_method : str


class IndividualInfo(TypedDict):
    """Stores a blueprint for individual information
    If any info is not present then make it equal to None"""
    name : str|None
    national_id : str|None
    phone : str|None
    email : str|None
    address : str|None
    age : int|None