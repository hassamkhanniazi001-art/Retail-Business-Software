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

 #TODO: have to make a typedict class for sale and purcahse and others
    
    def add_sales(self, product_name:str, product_id:str, quantity:int, sale_price:float, transaction_id:str) :
        '''Asks for information and makes SaleItems objects'''
        self.validate_sale_items(sale_price=sale_price, quantity=quantity,
                           )
        
        identity = self.__generate_id()
        self.total_sale_items_df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'sale_price' : sale_price,
            'transaction_id' : transaction_id
        }


    def validate_sale_items(self, sale_item_id=None, transaction_id=None, quantity=None, sale_price=None):
        """Just validaes wether the sale is validate If not It raises Custom errors
        Have a parameter new that accepts bool if set True that it is by default the sale would be consisdered 
        new sale if False sale would be considered for update purpose:
        1. Checks if quantity is not zero or negaitve.
        2. Checks if sale_price is not zero or negaitve.
        3. Checks if sale_item_id if given wether is present in data or not just in order to track data.

        
        Purpose
        -------
        Just to make methods synchronized.""" 
        if sale_item_id is not None:
            if not self.check_id(sale_item_id):
                raise InvalidId(f"Invalid sale Item ID ({sale_item_id}).")

        if quantity is not None:
            if quantity <= 0:
                raise InvalidQuantity(f"Quantity ({quantity}) shoudl not be less than or equal to zero.")

        if sale_price is not None:
            if sale_price <= 0:
                raise InvalidPrice(f"sale Price ({sale_price}) should not be negative.") 

        if transaction_id is not None :
            if transaction_id not in self.total_sale_items_df["transaction_id"].values:
                raise InvalidId(f"Invalid Transaction ID ({transaction_id}).")  



        
    def update_sale_item(self, sale_item_id, product_id=None, transaction_id=None, quantity=None,
                          sale_price=None, product_name=None)->None:
        self.validate_sale_items(sale_price=sale_price, quantity=quantity,
                           sale_item_id=sale_item_id)
        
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