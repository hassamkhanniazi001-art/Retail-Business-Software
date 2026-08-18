import random
import pandas as pd

class PurchaseItemsManager:
    def __init__(self) -> None:
        self.total_purchase_items_df = pd.DataFrame(
            columns=['product_name', 'product_id', 'quantity', 'purchase_price', 'transaction_id'],
            index=pd.Index([], name='transaction_item_id')
        )


    def add_purchases(self, product_name, product_id, quantity, purchase_price, transaction_id) :
        '''Asks for information and makes PurchaseItem objects'''
        identity = self.__generate_id()
        self.total_purchase_items_df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'purchase_price' : purchase_price,
            'transaction_id' : transaction_id
        }

    
    
    def update_purchase_item(self, purchase_item_id, transaction_id=None, quantity=None, product_id=None,
                              purchase_price=None, product_name=None)->None:
        if product_id is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'product_id'] = product_id
        if quantity is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'quantity'] = int(quantity)
        if transaction_id is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'transaction_id'] = transaction_id
        if purchase_price is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'purchase_price'] = float(purchase_price)
        if product_name is not None:
            self.total_purchase_items_df.loc[purchase_item_id, 'product_name'] = product_name
                



    def track_purchase_item_by_purchase_id(self, transaction_id) -> pd.DataFrame|pd.Series:
        '''Returns a DataFrame containing data for all PurchaseItems with provided transaction_id'''
        df = self.total_purchase_items_df[self.total_purchase_items_df["transaction_id"]==transaction_id]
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
    
    
