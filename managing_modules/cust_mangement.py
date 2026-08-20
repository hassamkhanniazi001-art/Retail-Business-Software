import random 
import pandas as pd
from typing import cast

from utils.helper import OptIndividualInfo, IndividualInfo
from utils.standards import Standards
from utils.exception_handling import InvalidId, InvalidAge

class CustomerManager:
    def __init__(self): 
        self.total_customers_df = pd.DataFrame(
                    columns=['address', 'national_id', 'age', 'phone', 'email', 'name'],
                    index=pd.Index([], name='customer_id'),
        )

    
    def add_new_customer(self, data:IndividualInfo):
        '''Adds a new Customer in the data and returns the id for that Customer'''
        if data['age']<Standards.minimum_age:
            raise InvalidAge(f"Age ({data["age"]}) should be at least equal to the Mininmum Age ({Standards.minimum_age}) written in Standards.")

        customer_id = self.__generate_id()
        self.total_customers_df.loc[customer_id] = {
                'name' : data["name"],
                'address' : data["address"],
                'national_id' : data["national_id"],
                'age' : data['age'],
                'phone': data["phone"],
                'email' : data["email"]
                }
        return customer_id

    

    def update_cust_data(self, customer_id, data:OptIndividualInfo):
        '''Updates the data of customers'''
        if not self.check_id(customer_id):
            raise InvalidId(f"Invalid Customer ID ({customer_id}).")

        pre_set_age = cast(int, self.total_customers_df.loc[customer_id, "age"])
        actual_age = data["age"] if data["age"] is not None else pre_set_age

        if actual_age < Standards.minimum_age:
            raise InvalidAge(f"Age ({actual_age}) should be at least equal to the Mininmum Age ({Standards.minimum_age}) written in Standards.")
        
        if data["name"] is not None:
            self.total_customers_df.loc[customer_id, 'name'] = data["name"]
        if data["email"] is not None:
            self.total_customers_df.loc[customer_id, 'email'] = data["email"]
        if data["age"] is not None:
            self.total_customers_df.loc[customer_id, 'age']= int(data["age"])
        if data["phone"] is not None:
            self.total_customers_df.loc[customer_id, 'phone'] = data["phone"]
        if data["address"] is not None:
            self.total_customers_df.loc[customer_id, 'address'] = data["address"]
        if data["national_id"] is not None:
            self.total_customers_df.loc[customer_id, 'national_id'] = data["national_id"]

# TODO: to make a property containing all ids instead of using 
            
    def check_id(self, identity) -> bool:
        return identity in self.total_customers_df.index


    def get_total_data(self):
        '''Returns the DataFrame containing all the data'''
        return self.total_customers_df


        
    def take_data(self, df:pd.DataFrame):
        '''Saves the data that has been given'''
        self.total_customers_df = df  

       

# __________________PRIVATE METHODS__________________

    def __generate_id(self): 
        while True:
            nums=''
            for _ in range(3):
                nums += str(random.randint(0, 9))
            test_code = 'CUS'+nums

            if test_code not in self.total_customers_df.index:
                return test_code