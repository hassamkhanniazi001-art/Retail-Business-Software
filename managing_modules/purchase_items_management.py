import random
import pandas as pd
from typing import cast

from utils.exception_handling import InvalidPrice, InvalidQuantity, InvalidId


class PurchaseItemsManager:
    def __init__(self) -> None:
        self.total_purchase_items_df = pd.DataFrame(
            columns=['product_name', 'product_id', 'quantity', 'purchase_price', 'transaction_id'],
            index=pd.Index([], name='transaction_item_id')
        )


    def validate_purchase_items(self, purchase_item_id=None, transaction_id=None, quantity=None, purchase_price=None):
        """Just validaes wether the purchase is validate If not It raises Custom errors
        Have a parameter new that accepts bool if set True that it is by default the purchase would be consisdered 
        new purchase if False purchase would be considered for update purpose:
        1. Checks if quantity is not zero or negaitve.
        2. Checks if purchase_price is not zero or negaitve.
        3. Checks if purchase_item_id if given wether is present in data or not in order to track data.

       
        Purpose
        -------
        Just to make methods synchronized.""" 
        if purchase_item_id is not None:
            if not self.check_id(purchase_item_id):
                raise InvalidId(f"Invalid Purchase Item ID ({purchase_item_id}).")

        if quantity is not None:
            if quantity <= 0:
                raise InvalidQuantity(f"Quantity ({quantity}) shoudl not be less than or equal to zero.")

        if purchase_price is not None:
            if purchase_price <= 0:
                raise InvalidPrice(f"purchase Price ({purchase_price}) should not be negative.") 

        if transaction_id is not None :
            if transaction_id not in self.total_purchase_items_df["transaction_id"].values:
                raise InvalidId(f"Invalid Transaction ID ({transaction_id}).")



            
    def add_purchases(self, product_name:str, product_id:str, quantity:int, purchase_price:float, transaction_id:str) :
        '''Asks for information and makes PurchaseItem objects'''                                                          
        identity = self.__generate_id()
        self.total_purchase_items_df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'purchase_price' : purchase_price,
            'transaction_id' : transaction_id
        }

    
    
    def update_purchase_item(self, purchase_item_id:str, transaction_id:str|None=None, quantity:int|None=None, product_id:str|None=None,
                              purchase_price:float|None=None, product_name:str|None=None) -> None:
        if not self.check_id(purchase_item_id):
            raise InvalidId(f"Invalid Purchase Item Id ({purchase_item_id}).")
        
        pre_set_quantity = cast(int, self.total_purchase_items_df.loc[purchase_item_id, "quantity"])
        pre_set_purchase = cast(float, self.total_purchase_items_df.loc[purchase_item_id, "purchase_price"])
        actual_quantity = quantity if quantity is not None else pre_set_quantity
        actual_purchase = purchase_price if purchase_price is not None else pre_set_purchase

        if actual_quantity <=0:
            raise InvalidQuantity(f"Quantity ({quantity}) should not be less than or ewual to zero.")
        if actual_purchase <= 0:
            raise InvalidPrice(f"Invalid Purchase Price ({purchase_price}).")
        
        if product_id is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'product_id'] = product_id
        if quantity is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'quantity'] = int(actual_quantity)
        if transaction_id is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'transaction_id'] = transaction_id
        if purchase_price is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'purchase_price'] = actual_purchase
        if product_name is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'product_name'] = product_name
                



    def track_purchase_item_by_purchase_id(self, transaction_id) -> pd.DataFrame|pd.Series|None:
        '''Returns a DataFrame containing data for all PurchaseItems with provided transaction_id'''
        df = self.total_purchase_items_df[self.total_purchase_items_df["transaction_id"]==transaction_id]
        if df.empty:
            return None
        else:
            return df


    def check_id(self, identity) -> bool:
        return identity in self.total_purchase_items_df.index
    

    #  ________________FILE HANDLING_____________________
    
    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_purchase_items_df
    
    
    
    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_purchase_items_df = df   
        
    
    #  _________________Private methods_______________________
    
    def __generate_id(self): 
        while True:
            nums=''
            for _ in range(3):
                nums += str(random.randint(0, 9))
            test_code = 'PI'+nums
            if test_code not in self.total_purchase_items_df.index:
                return test_code
    
    
