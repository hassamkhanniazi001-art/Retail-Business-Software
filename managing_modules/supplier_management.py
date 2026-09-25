import pandas as pd
import random

from utils.helper import IndividualInfo
from utils.standards import Standards
from utils.exception_handling import InvalidId, InvalidAge

class SupplierManager:
    def __init__(self) -> None:
        self.total_suppliers_df = pd.DataFrame(
            columns=['name', 'phone', 'email', 'address', 'national_id', "age"],
            index=pd.Index([], name='supplier_id')
        )


    def validate_for_supplier(self, age=None, supp_id=None):
        if supp_id is not None:
            if not self.check_id(supp_id ):
                raise InvalidId(f"Invalid Supplier ID ({supp_id})")

        if age is not None:
            if age<Standards.minimum_age:
                raise  InvalidAge(f"Age ({age}) should be at least equal to the Mininmum Age ({Standards.minimum_age}) written in Standards.") 


    def validate_data_integrity(self):
        pass        

    def add_suppliers(self, data:IndividualInfo) -> str:
        self.validate_for_supplier(age=data["age"])
        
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


    def update_data(self,supplier_id, data:IndividualInfo):
        self.validate_for_supplier(supp_id=supplier_id, age=data['age'])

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
            self.total_suppliers_df.loc[supplier_id, 'age'] = data["age"]  
    
    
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
                test_code = 'SUP'+nums
    
                if test_code not in self.total_suppliers_df.index:
                    return test_code
