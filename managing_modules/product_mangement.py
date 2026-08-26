from encodings.idna import sace_prefix
import random
import pandas as pd

from utils.exception_handling import InvalidId, InvalidPricelogic, InvalidPrice
class ProductManager:
    def __init__(self) -> None:
        self.total_products_df = pd.DataFrame(
                columns=['product_name', 'category', 'sale_price', 'purchase_price'],
                index=pd.Index([], name='product_id'),
                                )



    def validate_product(self, sale_price=None, purchase_price=None, product_id=None):
        if product_id is not None:
            if not self.check_id(product_id):
                raise InvalidId(f"Invalid sale Item ID ({product_id}).")

        if purchase_price is not None:
            if purchase_price <= 0:
                raise InvalidPrice(f"Quantity ({purchase_price}) shoudl not be less than or equal to zero.")

        if sale_price is not None:
            if sale_price <= 0:
                raise InvalidPrice(f"sale Price ({sale_price}) should not be negative.")

        self.validate_product_price(product_id=product_id, purchase_price=purchase_price, sale_price=sale_price)



    def validate_product_price(self, product_id=None, sale_price=None, purchase_price=None): 
        """Works with 2 conditions:
        1. give Product ID and any of Sale Price or Purchase Price and it will check the resulting price Logic.
        2. if there is not Product ID then give both prices to be compared.
        """
        if product_id is not None:
            product_data = self.get_product_data(product_id)
            cost = purchase_price if purchase_price is not None else product_data["purchase_price"]
            sale = sale_price if sale_price is not None else product_data["sale_price"]

            if sale<=cost:
                raise InvalidPricelogic(f"Sale Price ({sale}) should be greater than Purchase Price ({cost}).")

        if sale_price is not None and purchase_price is not None:
            if sale_price<=purchase_price:
                raise InvalidPricelogic(f"Sale Price ({sale_price}) should be greater than Purchase Price ({purchase_price}).")

            


    def add_new_product(self, product_name, category, sale_price, purchase_price) -> str:
        self.validate_product_price(sale_price=sale_price, purchase_price=purchase_price)

        pro_id = self.__generate_id()
        self.total_products_df.loc[pro_id] = {
            'product_name': product_name, 'category': category, 'sale_price': sale_price,
            'purchase_price': purchase_price
        }
        return pro_id


    def update_pro_data(self, product_id, new_name=None, new_cost=None, new_category=None,
                        new_sale=None ):
        self.validate_product(product_id=product_id, sale_price=new_sale, purchase_price=new_cost)

        if new_name is not None:
            self.total_products_df.loc[product_id, 'product_name'] = new_name
        if new_cost is not None:
            self.total_products_df.loc[product_id, 'purchase_price'] = float(new_cost)
        if new_category is not None:
            self.total_products_df.loc[product_id, 'category'] = new_category
        if new_sale is not None:
            self.total_products_df.loc[product_id, 'sale_price'] = float(new_sale)



    def get_product_data(self, product_id):
        '''Returns the stored data of the product by tracking it from given product_id'''
        if not self.check_id(product_id):
            raise InvalidId(f"Product Id {product_id} is invalid.")

        data = self.total_products_df.loc[product_id]
        return {
            "category": data.category,
            "product_name": data.product_name,
            "sale_price": data.sale_price,
            "purchase_price": data.purchase_price,
        }


    def check_id(self, product_id):
            return product_id in self.total_products_df.index


#  ___________________FILE HANDLING________________________
    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_products_df


    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_products_df = df



# ______________________PRIVATE METHODS_________________________
    def __generate_id(self):
        while True:
            nums=''
            for _ in range(3):
                nums += str(random.randint(0, 9))
            test_code = 'P'+nums
            if test_code not in self.total_products_df.index:
                return test_code