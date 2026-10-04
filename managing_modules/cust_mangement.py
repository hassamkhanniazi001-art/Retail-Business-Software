import pandas as pd

from utils.helper import IndividualInfo
from basic_modules.stake_holders import PrimaryLevelStakeHolder


class CustomerManager(PrimaryLevelStakeHolder):
    ID_PREFIX = "CUS"
    def __init__(self):
        df = pd.DataFrame(
            columns=['address', 'national_id', 'age', 'phone', 'email', 'name'],
            index=pd.Index([], name='customer_id'),
        )
        super().__init__(df)


    def add_new_customer(self, data:IndividualInfo):
        """Adds a new Customer in the data and returns the id for that Customer"""
        self._validate_for_individual(age=data['age'])

        customer_id = self._generate_id(self.ID_PREFIX)
        self.df.loc[customer_id] = {
            'name' : data["name"],
            'address' : data["address"],
            'national_id' : data["national_id"],
            'age' : data['age'],
            'phone': data["phone"],
            'email' : data["email"]
        }
        return customer_id


    def update_customer_data(self, customer_id, data:IndividualInfo):
        self._update_ind_data(customer_id, data)

