import pandas as pd

from utils.exception_handling import InvalidId, InvalidPriceLogic, InvalidPrice
from core.primary_class import PrimaryModule


class ProductManager(PrimaryModule):
    ID_PREFIX = "P"
    def __init__(self) -> None:
        df = pd.DataFrame(
                columns=['product_name', 'category', 'sale_price', 'purchase_price'],
                index=pd.Index([], name='product_id'),
                                )
        super().__init__(df)

    def validate_product(self, product_id=None, sale_price=None, purchase_price=None):
        """Validates product ID existence, individual price values, and price logic.

        Ensures both prices are above zero and that Sale Price is strictly
        greater than Purchase Price (using database fallbacks
        if product_id is provided).

        :param product_id: Represents product ID as assigned to each product
        :param sale_price: Represents sale price
        :param purchase_price: Represents purchase price
        """
        # 1. Validate Product ID existence
        if product_id is not None and not self.check_id(product_id):
            raise InvalidId(f"Invalid Product ID ({product_id}).")

        # 2. Validate individual price values (> 0)
        if purchase_price is not None and purchase_price <= 0:
            raise InvalidPrice(f"Purchase Price ({purchase_price}) must be greater than zero.")

        if sale_price is not None and sale_price <= 0:
            raise InvalidPrice(f"Sale Price ({sale_price}) must be greater than zero.")

        # 3. Fetch database fallbacks if product_id is provided
        if product_id is not None:
            product_data = self.get_product_data(product_id)
            if purchase_price is None:
                purchase_price = product_data["purchase_price"]
            if sale_price is None:
                sale_price = product_data["sale_price"]

        # 4. Validate business logic (Sale Price > Purchase Price)
        if sale_price is not None and purchase_price is not None:
            if sale_price <= purchase_price:
                raise InvalidPriceLogic(
                    f"Sale Price ({sale_price}) must be greater than Purchase Price ({purchase_price})."
                )


    def add_new_product(self,
                        product_name, category,
                        sale_price, purchase_price) -> str:
        self.validate_product(
            sale_price=sale_price,
            purchase_price=purchase_price)
        pro_id = self._generate_id(self.ID_PREFIX)
        self.df.loc[pro_id] = {
            'product_name': product_name, 'category': category,
            'sale_price': sale_price, 'purchase_price': purchase_price
        }
        return pro_id


    def update_pro_data(self,
                        product_id, new_name=None,
                        new_cost=None, new_category=None,
                        new_sale=None ):
        self.validate_product(
            product_id=product_id,
            sale_price=new_sale,
            purchase_price=new_cost)

        if new_name is not None:
            self.df.loc[product_id, 'product_name'] = new_name
        if new_cost is not None:
            self.df.loc[product_id, 'purchase_price'] = float(new_cost)
        if new_category is not None:
            self.df.loc[product_id, 'category'] = new_category
        if new_sale is not None:
            self.df.loc[product_id, 'sale_price'] = float(new_sale)



    def get_product_data(self, product_id):
        """Returns the stored data of the product by tracking it from given product_id"""
        if not self.check_id(product_id):
            raise InvalidId(f"Product ID {product_id} is invalid.")

        data = self.df.loc[product_id]
        return {
            "category": data.category,
            "product_name": data.product_name,
            "sale_price": data.sale_price,
            "purchase_price": data.purchase_price,
        }

