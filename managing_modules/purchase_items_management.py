import pandas as pd

from basic_modules.items import Item

class PurchaseItemsManager(Item):
    ID_PREFIX = "PI"
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['product_name', 'product_id', 'quantity', 'purchase_price', 'transaction_id'],
            index=pd.Index([], name='transaction_item_id')
        )
        super().__init__(df)

            
    def add_purchase_item(self, product_name:str, product_id:str, quantity:int, purchase_price:float, transaction_id:str) :
        """Asks for information and makes PurchaseItem objects"""
        self.validate_items(is_new=True, quantity=quantity, price=purchase_price, transaction_id=transaction_id)
        identity = self._generate_id(self.ID_PREFIX)
        self.df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'purchase_price' : purchase_price,
            'transaction_id' : transaction_id
        }

