import pandas as pd

from core.primary_class import PrimaryModule
from utils.exception_handling import InvalidPrice, InvalidQuantity, InvalidId

class Item(PrimaryModule):
    def __inti__(self, df:pd.DataFrame):
        super().__init__(df)


    def validate_items(self,
                       is_new:bool, item_id=None,
                       transaction_id=None,
                       quantity=None, price=None
                       ):
        """Just validates whether the transaction is validated
        If not It raises Custom errors
        1. Checks if quantity is zero or negative.
        2. Checks if price is zero or negative.
        3. Checks if sale_item_id, if given, whether is present
        in data or not.
        Just in order to track data.


        Purpose
        -------
        Just to make methods synchronized."""
        if quantity is not None:
            if quantity <= 0:
                raise InvalidQuantity(f"Quantity ({quantity}) should not be less than or equal to zero.")

        if price is not None:
            if price <= 0:
                raise InvalidPrice(f"Price ({price}) should not be negative.")

        if not is_new:
            if transaction_id is not None:
                if transaction_id not in self.df["transaction_id"].values:
                    raise InvalidId(f"Invalid Transaction ID ({transaction_id}).")

            if item_id is not None:
                if not self.check_id(item_id):
                    raise InvalidId(f"Invalid Item ID ({item_id}).")


    def update_item(self, item_id: str,
                    transaction_id: str|None=None,
                    quantity: int|None=None,
                    product_id: str|None=None,
                    purchase_price: float|int|None=None,
                    product_name: str|None=None,
                    sale_price:float|int|None=None
                    ) -> None:

        price = purchase_price if purchase_price is not None else sale_price
        self.validate_items(
            is_new=False, item_id=item_id,
            transaction_id=transaction_id,
            quantity=quantity, price=price
        )

        if product_id is not None:
            self.df.loc[item_id, 'product_id'] = product_id
        if quantity is not None:
            self.df.loc[item_id, 'quantity'] = int(quantity)
        if transaction_id is not None:
            self.df.loc[item_id, 'transaction_id'] = transaction_id
        if purchase_price is not None:
            self.df.loc[item_id, 'purchase_price'] = purchase_price
        if product_name is not None:
            self.df.loc[item_id, 'product_name'] = product_name
        if sale_price is not None:
            self.df.loc[item_id, 'sale_price'] = sale_price


    def track_items_by_transaction_id(self, transaction_id):
        """Returns a DataFrame containing data for all saleItems with provided transaction_id"""
        df = self.df[self.df["transaction_id"] == transaction_id]
        if df.empty:
            return None
        return df

