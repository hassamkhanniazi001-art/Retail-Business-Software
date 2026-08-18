import random
import pandas as pd



class ProductManager:
    def __init__(self) -> None:
        self.total_products_df = pd.DataFrame(
                columns=['product_name', 'category', 'sale_price', 'purchase_price'],
                index=pd.Index([], name='product_id'),
                                )



    def add_new_product(self, product_name, category, sale_price,
                        purchase_price) -> str:
        pro_id = self.__generate_id()
        self.total_products_df.loc[pro_id] = {
            'product_name': product_name, 'category': category, 'sale_price': sale_price,
            'purchase_price': purchase_price
        }
        return pro_id


    def update_pro_data(self, product_id, new_name=None, new_cost=None, new_category=None,
                        sale_price=None ):
        if new_name is not None:
            self.total_products_df.loc[product_id, 'product_name'] = new_name
        if new_cost is not None:
            self.total_products_df.loc[product_id, 'purchase_price'] = float(new_cost)
        if new_category is not None:
            self.total_products_df.loc[product_id, 'category'] = new_category
        if sale_price is not None:
            self.total_products_df.loc[product_id, 'sale_price'] = float(sale_price)


    def get_product_data(self, product_id):
        '''Returns the stored data of the product by tracking it from given product_id'''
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