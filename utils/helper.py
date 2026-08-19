from typing import TypedDict

class NewItemsinfo(TypedDict):
    product_name :str
    category :str
    sale_price : float
    purchase_price:float
    quantity : int
    max_capacity : int
    reorder_level : int


class OldItemsInfo(TypedDict):
    quantity : int
    purchase_price : float
    sale_price : float


class OptIndividualInfo(TypedDict):
    name : str|None
    national_id : str|None
    phone : str|None
    email : str|None
    address : str|None
    age : int|None

class IndividualInfo(TypedDict):
    name : str
    national_id : str
    phone : str
    email : str
    address : str
    age : int