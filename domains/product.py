import pandas as pd

from services.inventory_management import InventoryManager
from services.product_mangement import ProductManager
from utils.helper import NewItemsInfo

class Product:
    def __init__(self,
                 inventory: InventoryManager,
                 product: ProductManager,
                 ):
        self.inventory = inventory
        self.product = product



    @property
    def product_df(self):
        product_df = self.product.get_total_data()
        invent_df = self.inventory.get_total_data()
        df = pd.merge(
            product_df, invent_df,
            left_index=True,
            right_index=True
        )
        return df


    def get_product_data(self, product_id:str) ->NewItemsInfo|None:
        """Accepts the product ID and returns the product data
        combined from the inventory and product manager"""
        product = self.product.get_product_data(product_id)
        invent = self.inventory.get_product_data(product_id)
        if product and invent:
            data : NewItemsInfo = NewItemsInfo(
                quantity=invent["quantity"],
                purchase_price=product["purchase_price"],
                sale_price=product["sale_price"],
                max_capacity=invent["max_capacity"],
                reorder_level=invent["reorder_level"],
                category=product["category"],
                product_name=product["product_name"],
                    )
            return data
        return None
