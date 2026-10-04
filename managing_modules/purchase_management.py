import pandas as pd
import datetime as dt
import dateparser as dp
from typing import cast

from basic_modules.transaction import Transaction

class PurchaseManager(Transaction):
    ID_PREFIX = "PUR"
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['supplier_id', 'payment_method', 'input_date_time'],
            index=pd.Index([], name='transaction_id')
        )
        super().__init__(df)


    def add_purchase(self, supplier_id:str, payment_method:str, input_date_time:str|dt.datetime) -> str:
        """Makes Purchase objects and returns the Purchase ID"""
        self.validate_transaction(payment_method=payment_method)
        identity = self._generate_id(self.ID_PREFIX)

        if isinstance(input_date_time, str):
            input_date_time = cast(dt.datetime, dp.parse(input_date_time))    

        self.df.loc[identity] = {
            'supplier_id' : supplier_id,
            'payment_method' : payment_method,
            'input_date_time' : input_date_time
        }
        return identity

