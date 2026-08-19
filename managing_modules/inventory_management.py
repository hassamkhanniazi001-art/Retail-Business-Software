import pandas as pd
from typing import cast



class InventoryManager:
    def __init__(self) -> None:
        self.total_inventory_df = pd.DataFrame(
            columns=['max_capacity', 'quantity', 'reorder_level'],
            index=pd.Index([], name='product_id')
        )
        

    def new_products(self, quantity:int, max_capacity:int, reorder_level:int, product_id:str):
        if reorder_level >= max_capacity:
            raise ValueError("Reorder level cannot be greater than or equal to max capacity.")
        if quantity > max_capacity or quantity<reorder_level:
            raise ValueError(f"Quantity cannot be less than or equal to reorder level({reorder_level}) and it cannot be greater than max_capacity{max_capacity}.")
        if product_id in self.total_inventory_df.index:
            raise ValueError(f"Product ID {product_id} already exists.")
        if quantity<0:
            raise ValueError("Quantity cannot be negative.")
        
        self.total_inventory_df.loc[product_id] = {
            'max_capacity':max_capacity,
            'reorder_level':reorder_level,
            'quantity':quantity
        }


    def update_data(self, product_id:str, quantity:int|None=None,  max_capacity:int|None=None, 
                    reorder_level:int|None=None):
        if product_id not in self.total_inventory_df.index:
            raise ValueError(f"Product Id {product_id} is invalid.")
        if max_capacity is not None:
            self.total_inventory_df.loc[product_id, 'max_capacity'] = int(max_capacity)
        if reorder_level is not None:
            self.total_inventory_df.loc[product_id, 'reorder_level'] = int(reorder_level)
        if quantity is not None:
            max_capacity = cast(int, self.total_inventory_df.loc[product_id, "max_capacity"])
            reorder_level = cast(int, self.total_inventory_df.loc[product_id, "reorder_level"])
            if quantity > max_capacity or quantity <= reorder_level:
                raise ValueError(f"Quantity cannot be less than or equal to reorder level({reorder_level}) and it cannot be greater than max_capacity{max_capacity}.")
            self.total_inventory_df.loc[product_id, 'quantity'] = int(quantity)
        


    def get_product_data(self, product_id:str) -> dict[str, int]:
        if product_id not in self.total_inventory_df.index:
            raise ValueError(f"Product Id {product_id} is invalid.")
        
        data = self.total_inventory_df.loc[product_id]
        return {
        'quantity':data.quantity.item(),
        'max_capacity':data.max_capacity.item(),
        'reorder_level':data.reorder_level.item()
        }
    
    
# _____________FILE HANDLING____________
    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_inventory_df
    
    
    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_inventory_df = df
