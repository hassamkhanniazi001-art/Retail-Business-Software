import pandas as pd
import random
from typing import cast

from utils.helper import IndividualInfo, OptIndividualInfo
from utils.standards import Standards
from utils.exception_handling import InvalidId, InvalidAge

class SupplierManager:
    def __init__(self) -> None:
        self.total_suppliers_df = pd.DataFrame(
            columns=['name', 'phone', 'email', 'address', 'national_id', "age"],
            index=pd.Index([], name='supplier_id')
        )


    def add_suppliers(self, data:IndividualInfo) -> str:
        if data['age']<=Standards.minimum_age:
            raise  InvalidAge(f"Age ({data["age"]}) should be at least equal to the Mininmum Age ({Standards.minimum_age}) written in Standards.")
        
        supplier_id = self.__generate_id()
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
            raise InvalidId(f"Invalid Supplier ID ({supplier_id}).")
        
        pre_set_age = cast(int, self.total_suppliers_df.loc[supplier_id, "age"])
        actual_age = data["age"] if data["age"] is not None else pre_set_age
        if actual_age < Standards.minimum_age:
            raise InvalidAge(f"Age ({actual_age}) should be at least equal to the Mininmum Age ({Standards.minimum_age}) written in Standards.")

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
            self.total_suppliers_df.loc[supplier_id, 'age'] = actual_age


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
