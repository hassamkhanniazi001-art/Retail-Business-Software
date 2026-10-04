from typing import cast
from pathlib import Path
import pandas as pd

from managing_modules.cust_mangement import CustomerManager
from managing_modules.product_mangement import ProductManager
from managing_modules.supplier_management import SupplierManager
from managing_modules.inventory_management import InventoryManager
from managing_modules.purchase_management import PurchaseManager
from managing_modules.purchase_items_management import PurchaseItemsManager 
from managing_modules.sale_management import SaleManager
from managing_modules.sale_items_management import SaleItemsManager
from utils.helper import NewItemsInfo, OldItemsInfo, IndividualInfo


class Company:
    def __init__(self):
        self.customer_manager = CustomerManager()
        self.product_manager = ProductManager()
        self.supplier_manager = SupplierManager()
        self.purchase_manager = PurchaseManager()
        self.inventory_manager = InventoryManager()
        self.purchase_items_manager = PurchaseItemsManager()
        self.sale_items_manager = SaleItemsManager()
        self.sale_manager = SaleManager()


    @property
    def stake_holders_df(self):
        cust_df = self.customer_manager.get_total_data().copy()
        supp_df = self.supplier_manager.get_total_data().copy()

        cust_df['type'] = 'Customer'
        supp_df['type'] = 'Supplier'

        cust_df.index.rename(name="individual_id", inplace=True)
        supp_df.index.rename(name="individual_id", inplace=True)

        df = pd.concat(
            [cust_df, supp_df],
              axis=0
              )
        return df


    @property
    def product_data_df(self):
        product_df = self.product_manager.get_total_data().copy()
        invent_df = self.inventory_manager.get_total_data().copy()
        df = pd.merge(
            product_df, invent_df,
            left_index=True,
            right_index=True
        )
        return df


    @property
    def items_df(self):
        purchase_items = self.purchase_items_manager.get_total_data().copy()
        sale_items = self.sale_items_manager.get_total_data().copy()

        purchase_items['type'] = 'Purchase'
        sale_items['type'] = 'Sale'

        purchase_items.index.rename(name="transaction_item_id", inplace=True)
        sale_items.index.rename(name="transaction_item_id", inplace=True)

        sale_items.rename(columns={
            "sale_price" : "unit_price",
            "transaction_id" : "transaction_id"
            }, inplace=True)
        purchase_items.rename(columns={
            "purchase_price" : "unit_price",
            "transaction_id" : "transaction_id"
            }, inplace=True)
        
        df = pd.concat(
            [purchase_items, sale_items],
            axis=0
                )
        return df


    @property
    def transaction_df(self):
        purchase = self.purchase_manager.get_total_data().copy()
        sale = self.sale_manager.get_total_data().copy()

        purchase['type'] = 'Purchase'
        sale['type'] = 'Sale'

        purchase.index.rename(name="transaction_id", inplace=True)
        sale.index.rename(name="transaction_id", inplace=True)

        purchase.rename(columns={'supplier_id': 'individual_id'}, inplace=True)
        sale.rename(columns={'customer_id': 'individual_id'}, inplace=True)

        df = pd.concat(
            [purchase, sale],
            axis=0
            )
        return df


    def add_stakeholders(self, status, data:IndividualInfo) -> str|None:
        '''Adds a new Customer in the dataFrame 
        
        Returns the customer_id or supplier_id for the person depending upon the status'''
        if status.capitalize() == 'Customer':
            self.customer_manager.validate_for_customer(age=data['age'])

            identity = self.supplier_manager.add_suppliers(data=data)
            return identity

        elif status.capitalize() == 'Supplier':
            self.supplier_manager.validate_for_supplier(age=data['age'])

            identity = self.customer_manager.add_new_customer(data=data)
            return identity

        else:
            return None


    def _purchase_new_products(self, transaction_id, items:list[NewItemsInfo], payment_method:str) -> dict[str, str]:
        '''Add purchases and data in the company data and returns the ids with respect to name provided
        
        Note :
        -----
           Product names must be unique
        ----
        Returns a dictionary containing the product names as keys and the assigned ids as values'''
        for data in items:
            self.purchase_manager.validate_purchase(payment_method=payment_method, transaction_id=transaction_id)
            self.purchase_items_manager.validate_purchase_items(
                quantity=data['quantity'], purchase_price=data['purchase_price'] 
                )
            self.product_manager.validate_product(
                sale_price=data['sale_price'], purchase_price=data['purchase_price']
                )
            self.inventory_manager.validate_for_inventory(
                max_capacity=data['max_capacity'], quantity=data['quantity'], reorder_level=data['reorder_level'], is_new=True
                                                          )
        total_pro_ids = {}
        for data in items:
             # COMMITING PART
            product_id = self.product_manager.add_new_product(
                                product_name=data['product_name'], category=data['category'],
                                sale_price=data['sale_price'], purchase_price=data['purchase_price']
                                )
            self.inventory_manager.add_product(product_id=product_id, quantity=data['quantity'],  max_capacity=data['max_capacity'],
                                                    reorder_level=data['reorder_level'])
            self.purchase_items_manager.add_purchases(
                                    transaction_id=transaction_id,  product_id=product_id, product_name=data['product_name'],
                                    purchase_price=data['purchase_price'], quantity=data['quantity']
                                        )
            total_pro_ids[data['product_name']] = product_id
        return total_pro_ids 

        
            
    def _purchase_old_products(self, transaction_id: object, items: list[dict[str, OldItemsInfo]], payment_method: str) -> None:
        for item in items:
            product_id, product_info = next(iter(item.items()))
            self.purchase_manager.validate_purchase(payment_method=payment_method, transaction_id=transaction_id)
            self.purchase_items_manager.validate_purchase_items(
                quantity=product_info['quantity'], purchase_price=product_info['purchase_price'] 
                )
            self.product_manager.validate_product(
                sale_price=product_info['sale_price'], purchase_price=product_info['purchase_price'], product_id=product_id
                )
            self.inventory_manager.validate_for_inventory(quantity=product_info['quantity'], is_new=False)
            # COMMITING PART
            
        for item in items:
            product_id, product_info = next(iter(item.items()))
            raw_data:dict[str, NewItemsInfo] = self.__get_product_data([product_id])
            data : NewItemsInfo  = {
                new_item_key : new_item_value
                for dictionary in raw_data.values()
                for new_item_key, new_item_value in dictionary.items()
            }

            self.purchase_items_manager.add_purchases(product_id=product_id, product_name=data['product_name'],
                                purchase_price=product_info['purchase_price'], transaction_id=transaction_id,
                                quantity=product_info['quantity'])
            self.product_manager.update_pro_data(product_id=product_id, new_cost=product_info['purchase_price'],
                                                 new_sale=product_info['sale_price'])
            quantity:int =  product_info['quantity']
            self.inventory_manager.update_data(product_id=product_id, pur_quantity=quantity)



    def track_transaction_items_by_transaction_id(self, transaction_id: str, is_sale=True) -> pd.DataFrame|pd.Series|None:
        """Returns the df of transaction_items with given transaction_id 
        
        Parameters
        ----------
        * is_sale : bool = if set True then company will find for sale_items if set False company will find for purchase_items.
        """
        if is_sale:
            record = self.sale_items_manager.track_sale_item_by_sale_id(transaction_id)
        else:
            record = self.purchase_items_manager.track_purchase_item_by_purchase_id(transaction_id)

        return record

    
    def purchase_possible(self, items:dict[str, int]) -> dict[str, bool|None|tuple[int, int]]:
        '''Checks wether the purchase is possible by passing following conditions:
        * Wether there is any product with given product_id
        * Wether the new purchase exceeds the max_capacity level for any product.
        
        Returns
        --------
        * True : if quantity is not exceeding the set limit of max_capacity
        
        * (new_quantity, max_capacity) : if quantity is exceeding the set limit of max_capacity 
        (new_quantity=original+given_quantity)
        
        * False : if quantity is negative or zero.

        * None : if product_id is not present in the data'''

        result: dict[str, bool|None|tuple[int, int]] = {}

        for product_id, quantity in items.items():

            if self.product_manager.check_id(product_id):
                data = self.__get_product_data(list(items.keys()))
                data = cast(dict[str, NewItemsInfo], data)
    
                max_capacity:int = data[product_id]['max_capacity'] 
                old_quantity:int = data[product_id]['quantity']
                new_quantity:int = quantity + old_quantity
                
                if new_quantity > max_capacity:
                    result[product_id] = (new_quantity, max_capacity)
                else:
                    result[product_id] = True
                
                if quantity <= 0:
                    result[product_id] = False
            
            else:
                result[product_id] = None

        return result


    def make_purchase(self, supplier_id, input_date_time, payment_method, old_items:list[dict[str, OldItemsInfo]]=[], 
                      new_items:list[NewItemsInfo]=[]) -> dict[str, str]|None:
        if len(old_items) != 0:
            for item in old_items:
                for product_id, info in item.items():
                    self.product_manager.validate_product(
                        sale_price=info['sale_price'], purchase_price=info["purchase_price"], product_id=product_id
                                                          )
                    self.inventory_manager.validate_for_inventory(
                        quantity=info['quantity'], product_id=product_id, is_new=False
                                                                  )
                    self.purchase_manager.validate_purchase(payment_method=payment_method)
                    self.purchase_items_manager.validate_purchase_items(
                        quantity=info['quantity'], purchase_price=info['purchase_price']
                    )

        if len(new_items) != 0:
            for info in new_items:
                self.product_manager.validate_product(
                    sale_price=info['sale_price'], purchase_price=info["purchase_price"]
                                                        )
                self.inventory_manager.validate_for_inventory(
                    quantity=info['quantity'], is_new=True, max_capacity=info['max_capacity'], reorder_level=info['reorder_level']
                                                                )
                self.purchase_manager.validate_purchase(payment_method=payment_method)
                self.purchase_items_manager.validate_purchase_items(
                    quantity=info['quantity'], purchase_price=info['purchase_price']
                )

        #  ========= COMMITING PART ============
#TODO: have to make an exception layer for sale if demand is increasing from available stock
        if  (len(new_items)!=0) or (len(old_items) != 0):
            transaction_id = self.purchase_manager.add_purchase(
                supplier_id=supplier_id, payment_method=payment_method,
                input_date_time=input_date_time
                )
            if len(old_items) != 0:
                self._purchase_old_products(
                    transaction_id=transaction_id, items=old_items, payment_method=payment_method
                    )
            if len(new_items) != 0:
                product_ids = self._purchase_new_products(
                    transaction_id=transaction_id, items=new_items, payment_method=payment_method
                    )
                return product_ids
        return None

    def sale_possible(self, items:dict[str, int]) -> dict[str, bool|None|int] :
        """Check if the sale is possible to make by checking wether we have enough quantity.
        
        Parameter: items
        -----------------
        items should be a list of dictionaries containing product_ids as keys and quantity for respective id as value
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
        It returns a dictionary containing the product_ids as keys and boolean, None values as values of
        dictionary 

        * True : means that there is enough quantity to support the sale for that particular product
        * False : means that quantity entered is negative or zero
        * int : means that there is not enough quantity for that product and is representing the available quantity
        * None : means that there is no product with given id
        """
        result:dict[str, bool|None|int] = {}

        for product_id, quantity in items.items():
            if self.inventory_manager.check_id(product_id):
                product_data = self.inventory_manager.get_product_data(
                    product_id
                    )
                product_data = cast(dict, product_data)
                available_stock :int = product_data["quantity"]
                if quantity>available_stock:
                    result[product_id] = available_stock
                elif quantity<=0:
                    result[product_id] = False
                else:
                    result[product_id] = True

            else:
                result[product_id] = None
        return result



    def make_sale(self, customer_id, payment_method, input_date_time, items:dict[str, int]):
        '''Makes sales from the given data 
        
        Parameter: items
        -----------------
        items should be a list of dictionaries containing product_ids as keys and quantity for respective id as value
         eg
          ```python
           items:dict = {
           'P000' : 2,
           'P001' : 5,
           'P008' : 3
           } 
           ``` 
        '''
        self.sale_manager.validate_sale(payment_method=payment_method)
        for key, quantity in items.items():
            self.sale_items_manager.validate_sale_items(quantity=quantity)
            self.product_manager.validate_product(product_id=key)
            self.inventory_manager.validate_for_inventory(quantity=quantity, product_id=key, is_new=False)

        #   ========== COMMITING PART ===============
        total_data = self.__get_product_data(list(items.keys()))
        sale_identity = self.sale_manager.add_sales(
                            customer_id=customer_id, payment_method=payment_method,
                            input_date_time=input_date_time
                                            )
        for key, data in total_data.items():
            data = cast(NewItemsInfo, data)
            self.sale_items_manager.add_sales(
                product_id=key, sale_price=data['sale_price'], quantity=items[key],
                transaction_id=sale_identity, product_name=data['product_name']
            )
            remaining_quantity = data['quantity'] - items[key]
            self.inventory_manager.update_data(product_id=key, set_quantity=remaining_quantity)
        return sale_identity
        


    def __get_product_data(self, products_ids:list[str]) -> dict[str, NewItemsInfo|None]:
        '''Takes a list of product_ids.
                                -------
        Returns a dictionay containing product_ids as keys and the full data of the product from inventory and product manager as value.
        
        Returns
        ------
        It returns a dictionay as examplified below:
          ```python
        dictionay:dict[str, dict] = {
        'P000' : {
        'product_name' : 'Coca-Cola',
        'purchase_price' : 100,
        'sale_price' : 150,
        'category' : 'Drink',
        'quantity' : 28,
        'reorder_level : 10,
        'max_capcity' : 50
        }}
        ```
        
        Note
        length of returned dictionay is equal to length of the product_ids list provided 
        '''
        d = {}

        for product_id in products_ids:
            if not self.product_manager.check_id(product_id):
                d[product_id] = None
            else:
                b = cast(dict, self.inventory_manager.get_product_data(product_id))
                a = cast(dict, self.product_manager.get_product_data(product_id))
                a.update(b)
                d[product_id] = a
        return d

#TODO: have to divide the company class 
    def save_data(self, test_data=False) -> None:
        if not test_data:
            list_paths = ['data/items.csv', 'data/products.csv', 'data/stake_holders.csv', 'data/transactions.csv']
        else:
            list_paths = ['testdata/items.csv', 'testdata/products.csv', 'testdata/stake_holders.csv', 'testdata/transactions.csv']

        for path in list_paths:
            path = Path(path)
            
            if not path.exists():
                raise FileNotFoundError(f"Missing retail data file: {path.name}")
                
            if not path.is_file():
                raise IsADirectoryError(f"Expected a file, but found a directory: {path}")            

        self.stake_holders_df.columns = self.stake_holders_df.columns.str.strip()
        self.stake_holders_df.to_csv('data/stake_holders.csv', index=True)

        self.items_df.columns = self.items_df.columns.str.strip()
        self.items_df.to_csv('data/items.csv', index=True)

        self.transaction_df.columns = self.transaction_df.columns.str.strip()
        self.transaction_df.to_csv("data/transactions.csv", index=True)

        self.product_data_df.columns = self.product_data_df.columns.str.strip()
        self.product_data_df.to_csv("data/products.csv", index=True)
# TODO: have to make a structural base class for couple managers to ne inherited 


    def load_data(self, is_test_data=False) -> None:
        raw_data = self.read_csv(test_data=is_test_data)
        data = self.assign_df(raw_data, test_data=is_test_data)

        sale = data['sale'].set_index("transaction_id")
        self.sale_manager.take_data(sale)
        product = data['products'].set_index("product_id")
        self.product_manager.take_data(product)
        purchase = data['purchase'].set_index("transaction_id")
        self.purchase_manager.take_data(purchase)
        customer = data['customers'].set_index("customer_id")
        self.customer_manager.take_data(customer)
        suppliers = data['suppliers'].set_index("supplier_id")
        self.supplier_manager.take_data(suppliers)
        purchase_items = data['purchase_items'].set_index("transaction_item_id")
        self.purchase_items_manager.take_data(purchase_items)
        sale_items = data['sale_items'].set_index("transaction_item_id")
        self.sale_items_manager.take_data(sale_items)
        inventory = data['inventory'].set_index("product_id")
        self.inventory_manager.take_data(inventory)


#TODO: have to make a column property of each manager so to make another exception layer
#TODO: change Id prefixes for class managers as AI suggested
    def read_csv(self, test_data=False) -> dict[str, pd.DataFrame]:
        '''Read all csv files and return the raw data in a dict 
        containing 4 raw dataFrames with following key:
        
        Keys
        ---
        stake_holders, items, transactions, products'''
        if not test_data:
            list_paths_names = ['data/items.csv', 'data/products.csv', 'data/stake_holders.csv', 'data/transactions.csv']
        else:
            list_paths_names = ['tests/testdata/products.csv', 'tests/testdata/stake_holders.csv', "tests/testdata/items.csv", "tests/testdata/transactions.csv"]

        for path in list_paths_names:
            path = Path(path)

            if not path.exists():
                raise FileNotFoundError(f"Missing retail data file: {path.name}")    
            if not path.is_file():
                raise IsADirectoryError(f"Expected a file, but found a directory: {path}")

        if test_data:
            stake_holders = pd.read_csv('tests/testdata/stake_holders.csv', sep=r'\s*,\s*', engine='python')
            products = pd.read_csv("tests/testdata/products.csv", sep=r'\s*,\s*', engine='python')
            items = pd.read_csv('tests/testdata/items.csv', sep=r'\s*,\s*', engine='python')
            transactions = pd.read_csv("tests/testdata/transactions.csv", sep=r'\s*,\s*', engine='python')
    
        else:
            items = pd.read_csv('data/items.csv', sep=r'\s*,\s*', engine='python')
            transactions = pd.read_csv("data/transactions.csv", sep=r'\s*,\s*', engine='python')
            stake_holders = pd.read_csv('data/stake_holders.csv', sep=r'\s*,\s*', engine='python')
            products = pd.read_csv("data/products.csv", sep=r'\s*,\s*', engine='python')

        return {
                'stake_holders' : stake_holders,
                'items' : items,
                'transactions' : transactions,
                'products' : products
            }

    
    def assign_df(self, data:dict[str, pd.DataFrame], test_data=False) -> dict[str, pd.DataFrame]:
        '''Takes data with combined dataFrames and returns dataFrame
            syncronized with main data
            
            Returns
            ------
            A dictionary of dataFrames
            ```python
                {
                'customers' : cust_df,
                'products' : product_df,
                'inventory' : invent_df,
                'suppliers' : supp_df,
                'purchase_items' : purchase_items,
                'sale_items' : sale_items,
                'purchase' : purchase,
                'sale' : sale
                }
                ```
            ''' 
        if test_data:
            return self.assign_test_df(data)
        else:
            return self.assign_valid_df(data)

        
    def assign_valid_df(self, data:dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        """Assign valid dataFrames to their respective keys.
        Used for assinging dataframes for actual busisness."""
        product_df = data['products'][[
            'category', 'product_name', 'sale_price','purchase_price', 'product_id'
            ]]
        invent_df = data['products'][[
            'max_capacity', 'reorder_level', 'quantity', 'product_id'
        ]]

        cust_df = data['stake_holders'][
            data['stake_holders']['type']=='Customer'
            ].drop(columns='type')
        supp_df = data['stake_holders'][
            data['stake_holders']['type']=='Supplier'
            ].drop(columns='type')
        cust_df.rename(columns={'individual_id':'customer_id'}, inplace=True)
        supp_df.rename(columns={'individual_id':'supplier_id'}, inplace=True)

        purchse_items = data['items'][
            data['items']['type'] == 'Purchase'
            ].drop(columns='type')
        purchse_items.rename(columns={
            "unit_price":"purchase_price"
            }, inplace=True) 
        sale_items = data['items'][
            data['items']['type'] == 'Sale'
            ].drop(columns='type')
        sale_items.rename(columns={
            "unit_price":"sale_price"
            }, inplace=True) 

        purchase = data['transactions'][
            data['transactions']['type'] == 'Purchase'
            ].drop(columns='type')
        purchase.rename(columns={'individual_id':'supplier_id'}, inplace=True)
        sale = data['transactions'][
            data['transactions']['type'] == 'Sale'
            ].drop(columns='type')
        sale.rename(columns={'individual_id':'customer_id'}, inplace=True)

        return {
                    'customers' : cust_df,
                    'products' : product_df,
                    'inventory' : invent_df,
                    'suppliers' : supp_df,
                    'purchase_items' : purchse_items,
                    'sale_items' : sale_items,
                    'purchase' : purchase,
                    'sale' : sale
                }
    

    def assign_test_df(self, data:dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        """Used for assigning dataFrames for integration testing purpose. 
        It filters out the rows with exception and returns only valid dataFrames."""
        pro_except_less_data = data['products'][data["products"]["exception"].isnull()]
        product_df = pro_except_less_data[[
            'category', 'product_name', 'sale_price','purchase_price', 'product_id'
            ]]
        invent_df = pro_except_less_data[[
            'max_capacity', 'reorder_level', 'quantity', 'product_id'
        ]]

        cust_except_less_data = data['stake_holders'][data["stake_holders"]["exception"].isnull()]
        supp_except_less_data = data['stake_holders'][data["stake_holders"]["exception"].isnull()]
        cust_df = cust_except_less_data[
            cust_except_less_data['type']=='Customer'
            ].drop(columns=["type", "exception"])
        supp_df = supp_except_less_data[
            supp_except_less_data['type']=='Supplier'
            ].drop(columns=["type", "exception"])
        cust_df.rename(columns={'individual_id':'customer_id'}, inplace=True)
        supp_df.rename(columns={'individual_id':'supplier_id'}, inplace=True)

        pur_item_except_less_data = data['items'][data["items"]["exception"].isnull()]
        sale_item_except_less_data = data['items'][data["items"]["exception"].isnull()]
        purchse_items = pur_item_except_less_data[
            pur_item_except_less_data['type'] == 'Purchase'
            ].drop(columns=["type", "exception"])
        purchse_items.rename(columns={
            "unit_price":"purchase_price"
            }, inplace=True) 
        sale_items = sale_item_except_less_data[
            sale_item_except_less_data['type'] == 'Sale'
            ].drop(columns=["type", "exception"])
        sale_items.rename(columns={
            "unit_price":"sale_price"
            }, inplace=True) 

        pur_except_less_data = data['transactions'][data["transactions"]["exception"].isnull()]
        sale_except_less_data = data['transactions'][data["transactions"]["exception"].isnull()]
        purchase = pur_except_less_data[
            pur_except_less_data['type'] == 'Purchase'
            ].drop(columns=["type", "exception"])
        purchase.rename(columns={'individual_id':'supplier_id'}, inplace=True)
        sale = sale_except_less_data[
            sale_except_less_data['type'] == 'Sale'
            ].drop(columns=["type", "exception"])
        sale.rename(columns={'individual_id':'customer_id'}, inplace=True)

        return {
            'customers' : cust_df,
            'products' : product_df,
            'inventory' : invent_df,
            'suppliers' : supp_df,
            'purchase_items' : purchse_items,
            'sale_items' : sale_items,
            'purchase' : purchase,
            'sale' : sale
        }