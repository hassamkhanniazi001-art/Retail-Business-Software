import pandas as pd

class InventoryManager:
    def __init__(self) -> None:
        self.total_inventory_df = pd.DataFrame(
            columns=['max_capacity', 'quantity', 'reorder_level'],
            index=pd.Index([], name='product_id')
        )
        

    def new_products(self, quantity:int, max_capacity:int, reorder_level:int, product_id:str):
        self.total_inventory_df.loc[product_id] = {
            'max_capacity':max_capacity,
            'reorder_level':reorder_level,
            'quantity':quantity
        }


    def update_data(self, product_id:str, quantity:int|None=None,  max_capacity:int|None=None, 
                    reorder_level:int|None=None):
        if max_capacity is not None:
            self.total_inventory_df.loc[product_id, 'max_capacity'] = int(max_capacity)
        if quantity is not None:
            self.total_inventory_df.loc[product_id, 'quantity'] = int(quantity)
        if reorder_level is not None:
            self.total_inventory_df.loc[product_id, 'reorder_level'] = int(reorder_level)


    def get_product_data(self, product_id:str) -> dict[str, int]:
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
