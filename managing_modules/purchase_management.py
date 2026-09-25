import random 
import datetime as dt
import pandas as pd
import dateparser as dp
from typing import cast

from utils.exception_handling import InvalidId, PaymentError
from utils.standards import Standards


class PurchaseManager:
    def __init__(self) -> None:
        self.total_purchase_df = pd.DataFrame(
            columns=['supplier_id', 'payment_method', 'input_date_time'],
            index=pd.Index([], name='transaction_id')
        )


    def validate_purchase(self, transaction_id=None, payment_method=None):
        """Validaates if sale is valid:
        1. Chack if payment_method is supported
        2. Checks if transaction_id if given wether is present in data."""
        if payment_method is not None:
            if payment_method not in Standards.payment_methods:
                raise PaymentError(f"Payment Method ({payment_method}) not supported by Standards written ({Standards.payment_methods})")

        if transaction_id is not None:
            if not self.check_id(transaction_id):
                raise InvalidId(f"Invalid purchase Id ({transaction_id}).")

            
            
#TODO: df.index.name = id should have to be mentioned !
    def add_purchase(self, supplier_id:str, payment_method:str, input_date_time:str|dt.datetime) -> str:
        '''Makes Purchase objects and returns the Purchase ID'''
        self.validate_purchase(payment_method=payment_method)
        identity = self.__generate_id()

        if isinstance(input_date_time, str):
            input_date_time = cast(dt.datetime, dp.parse(input_date_time))    

        self.total_purchase_df.loc[identity] = {
            'supplier_id' : supplier_id,
            'payment_method' : payment_method,
            'input_date_time' : input_date_time
        }
        return identity




    def update_purchase(self, transaction_id, supplier_id=None, payment_method=None,
                        input_date_time:str|dt.datetime|None=None) -> None:
        if not self.check_id(transaction_id):
            raise InvalidId(f"Invalid Purcahse Id ({transaction_id}).")

        if supplier_id is not None:
            self.total_purchase_df.loc[transaction_id, 'supplier_id'] = supplier_id
        if payment_method is not None:
            self.total_purchase_df.loc[transaction_id, 'payment_method'] = payment_method
        if input_date_time is not None:
            if isinstance(input_date_time, str):
                input_date_time = cast(dt.datetime, dp.parse(input_date_time))        
            self.total_purchase_df.loc[transaction_id, 'input_date_time'] = input_date_time




    def check_id(self, identity) -> bool:
        return identity in self.total_purchase_df.index

    
    
    #  ________________FILE HANDLING_____________________   
    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_purchase_df
    
    
    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_purchase_df = df   



#  _________________Private methods_______________________
    def __generate_id(self): 
        while True:
            nums=''
            for _ in range(3):
                nums += str(random.randint(0, 9))
            test_code = 'PUR'+nums
            if test_code not in self.total_purchase_df.index:
                return test_code

