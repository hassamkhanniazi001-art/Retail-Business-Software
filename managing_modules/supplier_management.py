import pandas as pd

from basic_modules.stake_holders import PrimaryLevelStakeHolder
from utils.helper import IndividualInfo


class SupplierManager(PrimaryLevelStakeHolder):
    ID_PREFIX = "SUP"
    def __init__(self) -> None:
        df = pd.DataFrame(
            columns=['name', 'phone', 'email', 'address', 'national_id', "age"],
            index=pd.Index([], name='supplier_id')
        )
        super().__init__(df)


    def add_new_suppliers(self, data:IndividualInfo) -> str:
        self._validate_for_individual(age=data["age"])
        
        supplier_id = self._generate_id(self.ID_PREFIX)
        self.df.loc[supplier_id] = {
                'name' : data["name"],
                'address' : data["address"],
                'phone': data["phone"],
                'age' : data["age"],
                'email' : data["email"],
                'national_id' : data["national_id"]
                }
        return supplier_id


    def update_supplier_data(self, supplier_id:int, data:IndividualInfo) -> None:
        self._update_ind_data(supplier_id, data)
