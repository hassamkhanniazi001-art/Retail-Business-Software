import pandas as pd

from basic_modules.items import  Item

class SaleItemsManager(Item):
    ID_PREFIX = "SI"
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['product_name', 'product_id', 'quantity', 'sale_price', 'transaction_id'],
            index=pd.Index([], name='transaction_item_id')
        )
        super().__init__(df)


    def add_sale_item(self, product_name:str, product_id:str, quantity:int, sale_price:float, transaction_id:str) :
        """Asks for information and makes SaleItems objects"""
        self.validate_items(is_new=True, price=sale_price, quantity=quantity)
        identity = self._generate_id(self.ID_PREFIX)
        self.df.loc[identity] = {
            'product_name' : product_name,
            'product_id' : product_id,
            'quantity' : quantity,
            'sale_price' : sale_price,
            'transaction_id' : transaction_id
        }

