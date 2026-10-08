import datetime as dt
import pandas as pd
import dateparser as dp
from typing import cast

from core.transaction import Transaction

class SaleManager(Transaction):
    ID_PREFIX = "SAL"
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['customer_id', 'payment_method', 'input_date_time'],
            index=pd.Index([], name='transaction_id')
        )
        super().__init__(df)

     
    def add_sales(self, customer_id, payment_method, input_date_time:dt.datetime|str) :
        """Asks for information and makes Sales objects"""
        self.validate_transaction(payment_method=payment_method)

        identity = self._generate_id(self.ID_PREFIX)
        if isinstance(input_date_time, str):
            input_date_time = cast(dt.datetime, dp.parse(input_date_time))

        self.df.loc[identity] = {
            'customer_id' : customer_id,
            'payment_method' : payment_method,
            'input_date_time' : input_date_time
        }
        return identity        

