import pandas as pd
import random

from utils.helper import IndividualInfo, OptIndividualInfo
from utils.standards import Standards

class SupplierManager:
    def __init__(self) -> None:
        self.total_suppliers_df = pd.DataFrame(
            columns=['name', 'phone', 'email', 'address', 'national_id', "age"],
            index=pd.Index([], name='supplier_id')
        )


    def add_suppliers(self, data:IndividualInfo) -> str:
        if data['age']<=Standards.minimum_age:
            raise ValueError(f"Invalid Age ({data["age"]}).")
        supplier_id = self.__generate_id()
        # actually making dataframes from information
        self.total_suppliers_df.loc[supplier_id] = {
                'name' : data["name"],
                'address' : data["address"],
                'phone': data["phone"],
                'age' : data["age"],
                'email' : data["email"],
                'national_id' : data["national_id"]
                }
        return supplier_id


    def update_data(self,supplier_id, data:OptIndividualInfo):
        if not self.check_id(supplier_id):
            raise ValueError(f"Invalid supplier ID ({supplier_id}).")
        if data["name"] is not None:
            self.total_suppliers_df.loc[supplier_id, 'name'] = data["name"]
        if data["phone"] is not None:
            self.total_suppliers_df.loc[supplier_id, 'phone'] = data["phone"]
        if data["email"] is not None:
            self.total_suppliers_df.loc[supplier_id, 'email'] = data["email"]
        if data["address"] is not None:
            self.total_suppliers_df.loc[supplier_id, 'address'] = data["address"]
        if data["national_id"] is not None:
            self.total_suppliers_df.loc[supplier_id, 'national_id'] = data["national_id"]
        if data["age"] is not None:
            if data['age']<=Standards.minimum_age:
                raise ValueError(f"Invalid Age ({data["age"]}).")
            self.total_suppliers_df.loc[supplier_id, 'age'] = int(data["age"])


    def check_id(self, identity):
        '''Returns the DataFrame containing all the data'''
        return identity in self.total_suppliers_df.index

    
#__________________FILE HANDLING_________________
    def get_total_data(self):
        return self.total_suppliers_df


    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_suppliers_df = df


# _______________PRIVATE METHODS_______________
    def __generate_id(self): 
            while True:
                nums=''
                for _ in range(3):
                    nums += str(random.randint(0, 9))
                test_code = 'S'+nums
    
                if test_code not in self.total_suppliers_df.index:
                    return test_code
