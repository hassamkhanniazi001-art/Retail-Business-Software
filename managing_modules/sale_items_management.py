import random
import pandas as pd
from typing import cast

from utils.exception_handling import InvalidPrice, InvalidQuantity, InvalidId


class SaleItemsManager:
    def __init__(self) -> None:
        self.total_sale_items_df = pd.DataFrame(
            columns=['product_name', 'product_id', 'quantity', 'sale_price', 'transaction_id'],
            index=pd.Index([], name='transaction_item_id')
        )

    
    def add_sales(self, product_name:str, product_id:str, quantity:int, sale_price:float, transaction_id:str) :
        '''Asks for information and makes SaleItems objects'''
        if quantity<=0 :
            raise InvalidQuantity(f"Quantity ({quantity}) should not be negative.")
        if sale_price<=0:
            raise InvalidPrice(f"Price ({sale_price}) should not be negative or Zero.")
        
        identity = self.__generate_id()
        self.total_sale_items_df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'sale_price' : sale_price,
            'transaction_id' : transaction_id
        }
        

    def update_sale_item(self, sale_item_id, product_id=None, transaction_id=None, quantity=None,
                          sale_price=None, product_name=None)->None:
        if not self.check_id(sale_item_id):
            raise InvalidId(f"Invalid Sale Item Id ({sale_item_id}).")

        pre_set_quantity = cast(int, self.total_sale_items_df.loc[sale_item_id, "quantity"])
        pre_set_sale = cast(float, self.total_sale_items_df.loc[sale_item_id, "sale_price"])
        actual_quantity = quantity if quantity is not None else pre_set_quantity
        actual_sale = sale_price if sale_price is not None else pre_set_sale

        if actual_quantity <=0:
            raise InvalidQuantity(f"Quantity ({quantity}) shoudl not be less than or ewual to zero.")
        if actual_sale <= 0:
            raise InvalidPrice(f"Invalid Sale Price ({sale_price}).")
        
        if product_id is not None:
            self.total_sale_items_df.loc[sale_item_id, 'product_id'] = product_id
        if quantity is not None:
            self.total_sale_items_df.loc[sale_item_id, 'quantity'] = int(quantity)
        if transaction_id is not None:
            self.total_sale_items_df.loc[sale_item_id, 'transaction_id'] = transaction_id
        if sale_price is not None:
            self.total_sale_items_df.loc[sale_item_id, 'sale_price'] = float(sale_price)
        if product_name is not None:
            self.total_sale_items_df.loc[sale_item_id, 'product_name'] = product_name



    def track_sale_item_by_sale_id(self, transaction_id) -> pd.DataFrame|pd.Series|None:
        '''Returns a DataFrame containing data for all saleItems with provided transaction_id'''
        df = self.total_sale_items_df[self.total_sale_items_df["transaction_id"]==transaction_id]
        if df.empty:
            return None
        return df


    def check_id(self, identity) -> bool:
        return identity in self.total_sale_items_df.index
    
    
    #  ________________FILE HANDLING_____________________
    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_sale_items_df   

    
    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_sale_items_df = df   

    
    #  _________________Private methods_______________________
    def __generate_id(self): 
        while True:
            nums=''
            for _ in range(3):
                nums += str(random.randint(0, 9))
            test_code = 'SI'+nums
            if test_code not in self.total_sale_items_df.index:
                return test_code