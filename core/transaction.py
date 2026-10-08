import pandas as pd
import datetime as dt
import dateparser as dp
from typing import cast

from core.primary_class import PrimaryModule
from utils.exception_handling import InvalidId, PaymentError
from utils.standards import Standards

class Transaction(PrimaryModule):
    def __init__(self, df:pd.DataFrame) -> None:
        super().__init__(df)


    def validate_transaction(self, transaction_id=None, payment_method=None):
        """Validates if sale is valid:
        1. Chack if payment_method is supported
        2. Checks if transaction_id if given whether is present in data."""
        if payment_method is not None:
            if payment_method not in Standards.payment_methods:
                raise PaymentError(
                    f"Payment Method ({payment_method}) not supported by Standards written ({Standards.payment_methods})")

        if transaction_id is not None:
            if not self.check_id(transaction_id):
                raise InvalidId(f"Invalid purchase ID ({transaction_id}).")


#TODO: have to make a verifier that verifies that the supplier id for example entered in transaction methods is valid
    def update_transaction(self, transaction_id, sup_id=None, payment_method=None,
                        input_date_time:str|dt.datetime|None=None, cust_id=None) -> None:
        if not self.check_id(transaction_id):
            raise InvalidId(f"Invalid transaction ID ({transaction_id}).")

        if sup_id is not None:
            self.df.loc[transaction_id, 'supplier_id'] = sup_id
        if payment_method is not None:
            self.df.loc[transaction_id, 'payment_method'] = payment_method
        if input_date_time is not None:
            if isinstance(input_date_time, str):
                input_date_time = cast(dt.datetime, dp.parse(input_date_time))
            self.df.loc[transaction_id, 'input_date_time'] = input_date_time
        if cust_id is not None:
            self.df.loc[transaction_id, 'customer_id'] = cust_id
