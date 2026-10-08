import pandas as pd
from typing import cast

from core.primary_class import PrimaryModule
from utils.exception_handling import InvalidQuantity, InvalidId, InvalidStorageLogic, InvalidProcessing


class InventoryManager(PrimaryModule):
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['max_capacity', 'quantity', 'reorder_level'],
            index=pd.Index([], name='product_id')
        )
        super().__init__(df)


    def validate_for_inventory(self, is_new:bool, max_capacity=None, quantity=None, reorder_level=None, product_id=None):
        """Validates the data for a single product.
        :param is_new: if set to True the product-id if given will not be considered.
        :param max_capacity: maximum capacity of the product.
        :param quantity: quantity of the product.
        :param reorder_level: reorder level of the product.
        :param product_id: product ID.
        """
        if quantity is not None:
            if quantity<0:
                raise InvalidQuantity("Quantity cannot be negative.")

        if product_id is not None and not is_new:
            if product_id not in self.df.index:
                    raise InvalidId(f"Invalid Product ID ({product_id}):ID already present.")

            if max_capacity is not None  or reorder_level is not None:
                max_capacity = max_capacity if max_capacity is not None else int(self.df.loc[product_id, "max_capacity"])
                reorder_level = reorder_level if reorder_level is not None else int(self.df.loc[product_id, "reorder_level"])

                if max_capacity<=reorder_level:
                    raise InvalidStorageLogic(f"Max Capacity ({max_capacity}) must be greater than Reorder Level ({reorder_level}).")
                if max_capacity<=0 or reorder_level<0:
                    raise InvalidStorageLogic(
                            f"Max_capacity {max_capacity} must be greater than 0 and "
                            f"reorder_level {reorder_level} can be at least 0."
                    )

        if max_capacity is not None and reorder_level is not None:
            if max_capacity<=reorder_level:
                raise InvalidStorageLogic(f"Max Capacity ({max_capacity}) must be greater than Reorder Level ({reorder_level}).")
            if max_capacity <= 0 or reorder_level < 0:
                raise InvalidStorageLogic(
                    f"max_capacity {max_capacity} must be greater than 0 and reorder_level {reorder_level} can be at least 0.")


    def add_product(self, quantity:int, max_capacity:int, reorder_level:int, product_id:str):
        self.validate_for_inventory(
            is_new=True,
            max_capacity=max_capacity,
            reorder_level=reorder_level,
            product_id=product_id,
            quantity=quantity
              )
        self.df.loc[product_id] = {
            'max_capacity':max_capacity,
            'reorder_level':reorder_level,
            'quantity':quantity
        }


    def update_data(self, product_id:str, set_quantity:int|None=None,  new_max_capacity:int|None=None,
                    new_reorder_level:int|None=None, pur_quantity:int|None=None, sale_quantity:int|None=None):
        """Updates the data for a single product by accepting its ID."""
        quantities = (set_quantity, pur_quantity, sale_quantity)
        if 2 <= sum(type(q) is int for q in quantities):
            raise InvalidProcessing

        temp_quantity = sale_quantity if sale_quantity is not None else pur_quantity
        given_quantity = set_quantity if set_quantity is not None else temp_quantity
        self.validate_for_inventory(
            is_new=False,
            product_id=product_id,
            max_capacity=new_max_capacity,
            reorder_level=new_reorder_level,
            quantity=given_quantity)


        if new_max_capacity is not None:
            self.df.loc[product_id, 'max_capacity'] = int(new_max_capacity)
        if new_reorder_level is not None:
            self.df.loc[product_id, 'reorder_level'] = int(new_reorder_level)
        if set_quantity is not None:
            self.df.loc[product_id, 'quantity'] = int(set_quantity)
        if pur_quantity is not None:
            old_quantity = self.df.loc[product_id]['quantity']
            resultant_quantity = old_quantity + pur_quantity
            self.df.loc[product_id, "quantity"] = resultant_quantity
        elif sale_quantity is not None:
            old_quantity = self.df.loc[product_id]['quantity']
            resultant_quantity = old_quantity - sale_quantity
            self.df.loc[product_id, "quantity"] = resultant_quantity
        elif set_quantity is not None:
            self.df.loc[product_id, "quantity"] = set_quantity



    def get_product_data(self, product_id:str) -> dict[str, int]|None:
        self.validate_for_inventory(is_new=False, product_id=product_id)
        data = self.df.loc[product_id]
        quantity = cast(int, data.quantity)
        max_capacity = cast(int, data.max_capacity)
        reorder_level = cast(int, data.reorder_level)
        return {
        'quantity':quantity,
        'max_capacity':max_capacity,
        'reorder_level': reorder_level
        }
