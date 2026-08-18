from math import e
from typing import cast
import pandas as pd

from managing_modules.cust_mangement import CustomerManager
from managing_modules.product_mangement import ProductManager
from managing_modules.supplier_management import SupplierManager
from managing_modules.inventory_management import InventoryManager
from managing_modules.purchase_management import PurchaseManager
from managing_modules.purchase_items_management import PurchaseItemsManager 
from managing_modules.sale_management import SaleManager
from managing_modules.sale_items_management import SaleItemsManager
from utils.helper import NewItemsinfo, OldItemsInfo, IndividualInfo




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
        cust_df['type'] = 'Customer'
        supp_df = self.supplier_manager.get_total_data().copy()
        supp_df['type'] = 'Supplier'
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
        purchase_items['type'] = 'Purchase'
        sale_items = self.sale_items_manager.get_total_data().copy()
        sale_items['type'] = 'Sale'
        df = pd.concat(
            [purchase_items, sale_items],
            axis=0
                )
        return df


    @property
    def transaction_df(self):
        purchase = self.purchase_manager.get_total_data().copy()
        purchase['type'] = 'Purchase'
        sale = self.sale_manager.get_total_data().copy()
        sale['type'] = 'Sale'
        df = pd.concat(
            [purchase, sale],
            axis=0
            )
        return df


    def add_stakeholders(self, status, data:IndividualInfo) -> str|None:
        '''Adds a new Customer in the DataFrame 
        
        Returns the customer_id or supplier_id for the person depending upon the status'''
        if status.capitalize() == 'Supplier':
            identity = self.supplier_manager.add_suppliers(data=data)
            return identity

        elif status.capitalize() == 'Customer':
            identity = self.customer_manager.add_new_customer(data=data)
            return identity

        else:
            return None


    def __purchases_new_product(self, transaction_id, items:list[NewItemsinfo]) -> dict[str, str]:
        '''Add purchases and data in the comapany data and returns the ids with respect to name provided 
        
        Note :
        -----
           Product names must be unique
        ----
        Returns a dictionary containging the product names as keys and the assigned ids as values'''
        total_pro_ids = {}
        for data in items:
            product_id = self.product_manager.add_new_product(
                                product_name=data['product_name'], category=data['category'],
                                sale_price=data['sale_price'], purchase_price=data['purchase_price']
                                )
            self.purchase_items_manager.add_purchases(
                                    transaction_id=transaction_id,  product_id=product_id, product_name=data['product_name'],
                                    purchase_price=data['purchase_price'], quantity=data['quantity']
                                        )
            self.inventory_manager.new_products(product_id=product_id, quantity=data['quantity'],  max_capacity=data['max_capacity'],
                                                reorder_level=data['reorder_level'])
            total_pro_ids[data['product_name']] = product_id
        return total_pro_ids 

        
            
    def __purchase_old_product(self, transaction_id, items:list[dict[str, OldItemsInfo]]):
        for item in items:
            product_id, product_info = next(iter(item.items()))
            data = self.__get_product_data(product_id)
            self.purchase_items_manager.add_purchases(product_id=product_id, product_name=data['product_name'],
                                                      purchase_price=product_info['purchase_price'], transaction_id=transaction_id,
                                                      quantity=product_info['quantity'])
            self.product_manager.update_pro_data(product_id=product_id, new_cost=product_info['purchase_price'],
                                                 sale_price=product_info['sale_price'])
            old_quantity = cast(int, data['quantity'])
            new_quantity = product_info['quantity']+old_quantity
            self.inventory_manager.update_data(product_id=product_id, quantity=new_quantity)



    def purchase_possible(self, items:dict[str, int]) -> dict[str, bool|None|tuple[int, int]]:
        '''Checks wether the purchase is possible by passing following conditions:
        * Wether there is any product with given product_id
        * Wether the new purchase exceeds the max_capacity level for any product.
        
        Returns
        --------
        * True : if quantity is not exceeding the set limit of max_capcaity
        
        * (new_quantity, max_capacity) : if quantity is exceeding the set limit of max_capacity 
        (new_quantity=original+given_quantity)
        
        * None : if product_id is not present in the data'''

        result: dict[str, bool|None|tuple[int, int]] = {}

        for product_id, quantity in items.items():

            if self.product_manager.check_id(product_id):
                data = self.__get_product_data(list(items.keys()))
                max_capacity = data[product_id]['max_capacity']
                new_quantity = quantity+data[product_id]['quantity']

                if new_quantity > max_capacity:
                    result[product_id] = (new_quantity, max_capacity)

                else:
                    result[product_id] = True

            else:
                result[product_id] = None

        return result



    def make_purchase(self, supplier_id, input_date_time, payment_method, old_items:list[dict[str, OldItemsInfo]]=[], 
                      new_items:list[NewItemsinfo]=[]) -> dict[str, str]|None:
        '''                 HAVE TO MAKE A DOCSTRING                 '''

        if  (len(new_items)!=0) or (len(old_items) != 0):

            transaction_id = self.purchase_manager.add_purchase(
                supplier_id=supplier_id, payment_method=payment_method,
                input_date_time=input_date_time
                )
            if len(old_items) != 0:
                self.__purchase_old_product(
                    transaction_id=transaction_id, items=old_items
                    )

            if len(new_items) != 0:
                product_ids = self.__purchases_new_product(
                    transaction_id=transaction_id, items=new_items
                    )
                return product_ids




    def check_sale_possible(self, items:dict[str, int]) :
        '''Check if the sale is possible to make by checking wether we have enough quantity.
        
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
        It returns a dictionay containg the product_ids as keys and boolean, None values as values of 
        dictionary 

        * True : means that there is enough quantity to support the sale for that particular product
        * False : means that there is not enough quantity for that product
        * None : means that there is no product with given id'''
        result:dict[str, bool|None] = {}

        for product_id, quantity in items.items():

            if self.product_manager.check_id(product_id):
                available_stock :int = self.inventory_manager.get_product_data(
                    product_id
                    )['quantity']

                if quantity>available_stock:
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
        sale_identity = self.sale_manager.add_sales(
                            customer_id=customer_id, payment_method=payment_method,
                            input_date_time=input_date_time
                                            )
        total_data = self.__get_product_data(list(items.keys()))
        for key, data in total_data.items():
            if isinstance(data, dict):
                self.sale_items_manager.add_sales(
                    product_id=key, sale_price=data['sale_price'], quantity=items[key],
                    transaction_id=sale_identity, product_name=data['product_name']
                )
                remaining_quantity = data['quantity'] - items[key]
                self.inventory_manager.update_data(product_id=key, quantity=remaining_quantity)
        return sale_identity
        


    def __get_product_data(self, products_ids:list[str]|str) -> dict[str, NewItemsinfo]|NewItemsinfo:
        '''Takes a list of product_ids.
                                -------
        Returns a dictionay containing product_ids as keys and the full data of the product from inventory 
        and product manager as values
        
        Returns
        ------
        It returns a dictionay as examplified below:
          ```python
        dictionay:dict[str, dict] = {
        'P000' : {
        'product_name' : 'Coca Cola',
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
        if isinstance(products_ids, list):
            d = {}
            for product_id in products_ids:
                b = self.inventory_manager.get_product_data(product_id)
                a = self.product_manager.get_product_data(product_id)
                a.update(b)
                d[product_id] = a
            return d
        else:
            b = self.inventory_manager.get_product_data(products_ids)
            a = self.product_manager.get_product_data(products_ids)
            a.update(b)
            return a


    def save_data(self) -> None:
        self.stake_holders_df.columns = self.stake_holders_df.columns.str.strip()
        self.stake_holders_df.to_csv('Data/stake_holders.csv', index=True)

        self.items_df.to_csv('Data/items.csv', index=True)
        self.items_df.columns = self.items_df.columns.str.strip()

        self.transaction_df.to_csv("Data/transactions.csv", index=True)
        self.transaction_df.columns = self.transaction_df.columns.str.strip()

        self.product_data_df.to_csv("Data/products.csv", index=True)
        self.product_data_df.columns = self.product_data_df.columns.str.strip()



    def load_data(self):
        '''Test'''
        raw_data = self.__read_csv()
        data = self.__assign_df(raw_data)
        self.sale_manager.take_data(data['sale'])
        self.product_manager.take_data(data['products'])
        self.purchase_manager.take_data(data['purchase'])
        self.customer_manager.take_data(data['customers'])
        self.supplier_manager.take_data(data['suppliers'])
        self.purchase_items_manager.take_data(data['purchase_items'])
        self.sale_items_manager.take_data(data['sale_items'])
        self.inventory_manager.take_data(data['inventory'])


#TODO: change Id prefixes for class managers as AI suggested

    def __read_csv(self) :
        '''Read all csv files and return the raw data in a dict 
        containing 4 raw DataFrames with following key:
        
        Keys
        ---
        stake_holders, items, transactions, products'''
        stake_holders = pd.read_csv('Data/stake_holders.csv', sep=r'\s*,\s*',engine='python')
        stake_holders.columns = stake_holders.columns.str.strip()

        items = pd.read_csv('Data/items.csv', sep=r'\s*,\s*', engine='python')
        items.columns = items.columns.str.strip()

        transactions = pd.read_csv("Data/transactions.csv", sep=r'\s*,\s*', engine='python')
        transactions.columns = transactions.columns.str.strip()

        products =  pd.read_csv("Data/products.csv", sep=r'\s*,\s*', engine='python')
        products.columns = products.columns.str.strip()

        return {
            'stake_holders' : stake_holders,
            'items' : items,
            'transactions' : transactions,
            'products' : products
        }


    
    def __assign_df(self, data):
        '''Takes data with combined DataFrames and returns DataFrame
        syncronized with main data
        
        Returns
        ------
        A dictionary of DataFrames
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
        product_df = data['products'][[
            'category', 'product_name', 'sale_price','purchase_price'
            ]]
        invent_df = data['products'][[
            'max_capacity', 'reorder_level', 'quantity'
        ]]


        cust_df = data['stake_holders'][
            data['stake_holders']['type']=='Customer'
            ].drop(columns='type')
        print(cust_df.columns)
        cust_df["customer_id"] = cust_df["individual_id"]
        cust_df = cust_df.drop(columns="individual_id")
        supp_df = data['stake_holders'][
            data['stake_holders']['type']=='Supplier'
            ].drop(columns='type')
        supp_df['supplier_id'] = supp_df["individual_id"]
        supp_df = supp_df.drop(columns="individual_id")


        purchse_items = data['items'][
            data['items']['type'] == 'Purchase'
            ].drop(columns='type')
        purchse_items['purchase_price'] = purchse_items["unit_price"]
        purchse_items = purchse_items.drop(columns="unit_price")
        sale_items = data['items'][
            data['items']['type'] == 'Sale'
            ].drop(columns='type')
        sale_items["sale_price"] = sale_items["unit_price"]
        sale_items = sale_items.drop(columns="unit_price")

        
        purchase = data['transactions'][
            data['transactions']['type'] == 'Purchase'
            ].drop(columns='type')
        purchase["supplier_id"] = purchase['individual_id']
        purchase = purchase.drop(columns="individual_id")
        sale = data['transactions'][
            data['transactions']['type'] == 'Sale'
            ].drop(columns='type')
        sale["customer_id"] = sale['individual_id']
        sale = sale.drop(columns="individual_id")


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