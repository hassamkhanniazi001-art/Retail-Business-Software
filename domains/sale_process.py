from typing import cast

from services.customer_management import  CustomerManager
from services.product_mangement import ProductManager
from services.inventory_management import InventoryManager
from services.sale_items_management import SaleItemsManager
from services.sale_management import  SaleManager
from utils.exception_handling import InvalidId


class Sale:
    """
        Domain-level coordinator for Sale operations.

        ```
        Responsibilities:
        - Validate Sale-related business rules.
        - Coordinate sale, product, inventory, supplier and item services.
        - Execute the complete sale workflow.

        This class should not directly manipulate DataFrames or persistence details.
        """
    def __init__(
            self,
            sale_items_manager: SaleItemsManager,
            sale_manager: SaleManager,
            inventory_manager: InventoryManager,
            product_manager: ProductManager,
            customer_manager: CustomerManager,
    ):
        self.sale_items_manager = sale_items_manager
        self.sale_manager = sale_manager
        self.inventory_manager = inventory_manager
        self.product_manager = product_manager
        self.customer_manager = customer_manager



    @property
    def items_df(self):
        return self.sale_items_manager.get_total_data()


    @property
    def transactions_df(self):
        return self.sale_manager.get_total_data()


    def _validate_customer_id_payment_method(self, customer_id:str|None=None, payment_method:str|None=None):
        if customer_id is not None and not self.customer_manager.check_id(customer_id):
            raise InvalidId(f"Customer ID ({customer_id}) is not valid.")

        if payment_method is not None:
            self.sale_manager.validate_transaction(
                payment_method=payment_method
            )


    def _validate_items(self, items: dict[str, int]|None=None):
        if items:
            for key, quantity in items.items():
                self.sale_items_manager.validate_items(
                    is_new=True,
                    quantity=quantity
                )
                self.product_manager.validate_product(
                    product_id=key
                )
                self.inventory_manager.validate_for_inventory(
                    quantity=quantity,
                    product_id=key,
                    is_new=False
                )


    def validate_sale(self, customer_id, payment_method, items: dict[str, int]):
        self._validate_customer_id_payment_method(
            customer_id=customer_id,
            payment_method=payment_method
        )
        self._validate_items(items)


    def sale_possible(
            self, items: dict[str, int]
                      ) -> dict[str, bool | None | int]:
        """Check if the sale is possible to make by checking
        whether we have enough quantity.

        Parameter: items
        -----------------
        items should be a list of dictionaries containing product_ids
        as keys and quantity for respective id as value
        eg
           ```python
            items:dict = {
            'P000' : 2,
            'P001' : 5,
            'P008' : 3
            }
        ```

        Returns
        -------
        It returns a dictionary containing the product_ids as keys
        and boolean, None values as values of
        dictionary

        * True :
            means that there is enough quantity to support the sale
            for that particular product
        * False :
            means that quantity entered is negative or zero
        * int :
            means that there is not enough quantity for that product
            and is representing the available quantity
        * None :
            means that there is no product with given id
        """
        result: dict[str, bool | None | int] = {}

        for product_id, quantity in items.items():
            if self.inventory_manager.check_id(product_id):
                product_data = self.inventory_manager.get_product_data(
                    product_id
                )
                product_data = cast(dict, product_data)
                available_stock: int = product_data["quantity"]
                if quantity > available_stock:
                    result[product_id] = available_stock
                elif quantity <= 0:
                    result[product_id] = False
                else:
                    result[product_id] = True

            else:
                result[product_id] = None
        return result


    def _make_sale(self,
                   customer_id, payment_method,
                   input_date_time, items: dict[str, int]
                   ):
        """Makes sales from the given data

        Parameter: items
        -----------------
        items should be a list of dictionaries containing
        product_ids as keys and quantity for respective
        id as value
         eg
          ```python
           items:dict = {
           'P000' : 2,
           'P001' : 5,
           'P008' : 3
           }
           ```
        """

        #   ========== COMMITING PART ===============
        sale_identity = self.sale_manager.add_sales(
            customer_id=customer_id, payment_method=payment_method,
            input_date_time=input_date_time
        )
        for product_id, demanded_quantity in items.items():
            total_data = self.product_manager.get_product_data(
                product_id=product_id
            )
            sale_identity = self.sale_manager.add_sales(
                customer_id=customer_id,
                payment_method=payment_method,
                input_date_time=input_date_time
            )
            self.sale_items_manager.add_sale_item(
                product_id=product_id,
                sale_price=total_data['sale_price'],
                quantity=demanded_quantity,
                transaction_id=sale_identity,
                product_name=total_data['product_name']
            )
            self.inventory_manager.update_data(
                product_id=product_id,
                sale_quantity=demanded_quantity,
            )
        return sale_identity



    def make_sale(self,
                  customer_id,
                  payment_method,
                  input_date_time,
                  items: dict[str, int]):
        """Makes sales from the given data
        Parameter: items
        """
        self.validate_sale(
            customer_id, payment_method, items
        )

        sale_id = self._make_sale(customer_id, payment_method, input_date_time, items)
        return sale_id
