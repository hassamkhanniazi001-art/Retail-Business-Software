import pandas as pd

from core.primary_class import PrimaryModule
from utils.standards import Standards
from utils.exception_handling import InvalidId, InvalidAge
from utils.helper import IndividualInfo

class PrimaryLevelStakeHolder(PrimaryModule):
    def __init__(self, df:pd.DataFrame):
        super().__init__(df)


    def validate_for_individual(self, age=None, ind_id=None):
        if ind_id is not None:
            if not self.check_id(ind_id):
                raise InvalidId(f"Invalid Supplier ID ({ind_id})")

        if age is not None:
            if age < Standards.minimum_age:
                raise InvalidAge(
                    f"Age ({age}) should be at least equal to the Minimum Age ({Standards.minimum_age}) written in Standards.")


    def _update_ind_data(self, ind_id, data:IndividualInfo):
        """Updates the data of customers and suppliers."""
        self.validate_for_individual(ind_id=ind_id, age=data['age'])

        if data["name"] is not None:
            self.df.loc[ind_id, 'name'] = data["name"]
        if data["email"] is not None:
            self.df.loc[ind_id, 'email'] = data["email"]
        if data["age"] is not None:
            self.df.loc[ind_id, 'age']= int(data["age"])
        if data["phone"] is not None:
            self.df.loc[ind_id, 'phone'] = data["phone"]
        if data["address"] is not None:
            self.df.loc[ind_id, 'address'] = data["address"]
        if data["national_id"] is not None:
            self.df.loc[ind_id, 'national_id'] = data["national_id"]
