from pathlib import Path
import pandas as pd
from pandas import DataFrame

from services.customer_management import CustomerManager
from services.inventory_management import InventoryManager
from services.product_mangement import ProductManager
from services.purchase_items_management import PurchaseItemsManager
from services.purchase_management import PurchaseManager
from services.sale_items_management import SaleItemsManager
from services.sale_management import SaleManager
from services.supplier_management import SupplierManager


class DataManager:

    DATA_DIR = Path("data")
    TEST_DATA_DIR = Path("tests/testdata")

    FILE_NAMES = {
        "items": "items.csv",
        "products": "products.csv",
        "stake_holders": "stake_holders.csv",
        "transactions": "transactions.csv",
    }

    def __init__(self,
                 sale_items_manager: SaleItemsManager,
                 sale_manager: SaleManager,
                 inventory_manager: InventoryManager,
                 product_manager: ProductManager,
                 customer_manager: CustomerManager,
                 purchase_items_manager: PurchaseItemsManager,
                 purchase_manager: PurchaseManager,
                 supplier_manager: SupplierManager,
                 ):
        self.sale_items_manager = sale_items_manager
        self.sale_manager = sale_manager
        self.inventory_manager = inventory_manager
        self.product_manager = product_manager
        self.customer_manager = customer_manager
        self.purchase_items_manager = purchase_items_manager
        self.purchase_manager = purchase_manager
        self.supplier_manager = supplier_manager


    @property
    def stakeholders_df(self) -> pd.DataFrame:
        customers = (
            self.customer_manager
            .get_total_data()
            .copy()
            .assign(type="Customer")
        )

        suppliers = (
            self.supplier_manager
            .get_total_data()
            .copy()
            .assign(type="Supplier")
        )

        customers.index = customers.index.rename("individual_id")
        suppliers.index = suppliers.index.rename("individual_id")

        return pd.concat([customers, suppliers], axis=0)


    @property
    def product_data_df(self) -> pd.DataFrame:
        products = self.product_manager.get_total_data().copy()
        inventory = self.inventory_manager.get_total_data().copy()

        return products.join(
            inventory,
            how="inner",
            validate="one_to_one",
        )


    @property
    def items_df(self) -> pd.DataFrame:
        purchase_items = (
            self.purchase_items_manager
            .get_total_data()
            .copy()
            .rename(columns={"purchase_price": "unit_price"})
            .assign(type="Purchase")
        )

        sale_items = (
            self.sale_items_manager
            .get_total_data()
            .copy()
            .rename(columns={"sale_price": "unit_price"})
            .assign(type="Sale")
        )

        purchase_items.index = purchase_items.index.rename(
            "transaction_item_id"
        )
        sale_items.index = sale_items.index.rename(
            "transaction_item_id"
        )

        return pd.concat([purchase_items, sale_items], axis=0)


    @property
    def transaction_df(self) -> pd.DataFrame:
        purchases = (
            self.purchase_manager
            .get_total_data()
            .copy()
            .assign(type="Purchase")
            .rename(columns={"supplier_id": "individual_id"})
        )

        sales = (
            self.sale_manager
            .get_total_data()
            .copy()
            .assign(type="Sale")
            .rename(columns={"customer_id": "individual_id"})
        )

        purchases.index = purchases.index.rename("transaction_id")
        sales.index = sales.index.rename("transaction_id")

        return pd.concat([purchases, sales], axis=0)


    @classmethod
    def _get_base_dir(cls, test_data: bool) -> Path:
        return cls.TEST_DATA_DIR if test_data else cls.DATA_DIR


    @classmethod
    def _get_paths(cls, test_data: bool) -> dict[str, Path]:
        base_dir = cls._get_base_dir(test_data)

        return {
            key: base_dir / filename
            for key, filename in cls.FILE_NAMES.items()
        }


    @staticmethod
    def _normalize_dataframe(df_to_be_normalized: pd.DataFrame) -> pd.DataFrame:
        df_to_be_normalized = df_to_be_normalized.copy()

        df_to_be_normalized.columns = df_to_be_normalized.columns.astype(str).str.strip()

        for column in df_to_be_normalized.select_dtypes(include="object"):
            df_to_be_normalized[column] = df_to_be_normalized[column].str.strip()

        return df_to_be_normalized


    @classmethod
    def read_csv(
            cls,
            test_data: bool = False,
    ) -> dict[str, DataFrame]:
        paths = cls._get_paths(test_data)
        data: dict[str, pd.DataFrame] = {}

        for key, path in paths.items():
            if not path.exists():
                raise FileNotFoundError(
                    f"Missing retail data file: {path}"
                )

            if not path.is_file():
                raise IsADirectoryError(
                    f"Expected a file, but found a directory: {path}"
                )

            df_to_be_normalized = pd.read_csv(
                path,
                skipinitialspace=True,
            )

            data[key] = cls._normalize_dataframe(df_to_be_normalized)

        return data



    def save_data(self, test_data: bool = False) -> None:
        paths = self._get_paths(test_data)

        for path in paths.values():
            path.parent.mkdir(parents=True, exist_ok=True)

        datasets = {
            "stake_holders": self.stakeholders_df,
            "items": self.items_df,
            "transactions": self.transaction_df,
            "products": self.product_data_df,
        }

        for key, df_to_be_saved in datasets.items():
            df_to_be_saved.to_csv(
                paths[key],
                index=True,
            )


    # ------------------------------------------------------------------
    # Loading / transformation
    # ------------------------------------------------------------------

    def load_data(self, is_test_data: bool = False) -> None:
        raw_data = self.read_csv(test_data=is_test_data)
        data = self.assign_df(
            raw_data,
            test_data=is_test_data,
        )

        self.sale_manager.take_data(
            data["sale"].set_index("transaction_id")
        )
        self.product_manager.take_data(
            data["products"].set_index("product_id")
        )
        self.purchase_manager.take_data(
            data["purchase"].set_index("transaction_id")
        )
        self.customer_manager.take_data(
            data["customers"].set_index("customer_id")
        )
        self.supplier_manager.take_data(
            data["suppliers"].set_index("supplier_id")
        )
        self.purchase_items_manager.take_data(
            data["purchase_items"].set_index("transaction_item_id")
        )
        self.sale_items_manager.take_data(
            data["sale_items"].set_index("transaction_item_id")
        )
        self.inventory_manager.take_data(
            data["inventory"].set_index("product_id")
        )


    def assign_df(
            self,
            data: dict[str, pd.DataFrame],
            test_data: bool = False,
    ) -> dict[str, pd.DataFrame]:
        if test_data:
            return self.assign_test_df(data)

        return self.assign_valid_df(data)


    @staticmethod
    def assign_valid_df(
            data: dict[str, pd.DataFrame],
    ) -> dict[str, pd.DataFrame]:

#==============Product Data================
        products = data["products"]
        product_df = products[
            [
                "category",
                "product_name",
                "sale_price",
                "purchase_price",
                "product_id",
            ]
        ].copy()
        inventory_df = products[
            [
                "max_capacity",
                "reorder_level",
                "quantity",
                "product_id",
            ]
        ].copy()

#=================StakeHolders=============
        stakeholders = data["stake_holders"]
        customer_df = (
            stakeholders.loc[
                stakeholders["type"] == "Customer"
                ]
            .drop(columns="type")
            .rename(columns={"individual_id": "customer_id"})
            .copy()
        )
        supplier_df = (
            stakeholders.loc[
                stakeholders["type"] == "Supplier"
                ]
            .drop(columns="type")
            .rename(columns={"individual_id": "supplier_id"})
            .copy()
        )

#===================Items=====================
        items = data["items"]
        purchase_items = (
            items.loc[items["type"] == "Purchase"]
            .drop(columns="type")
            .rename(columns={"unit_price": "purchase_price"})
            .copy()
        )
        sale_items = (
            items.loc[items["type"] == "Sale"]
            .drop(columns="type")
            .rename(columns={"unit_price": "sale_price"})
            .copy()
        )

#=================Transactions==================
        transactions = data["transactions"]
        purchase = (
            transactions.loc[transactions["type"] == "Purchase"]
            .drop(columns="type")
            .rename(columns={"individual_id": "supplier_id"})
            .copy()
        )
        sale = (
            transactions.loc[transactions["type"] == "Sale"]
            .drop(columns="type")
            .rename(columns={"individual_id": "customer_id"})
            .copy()
        )

        return {
            "customers": customer_df,
            "products": product_df,
            "inventory": inventory_df,
            "suppliers": supplier_df,
            "purchase_items": purchase_items,
            "sale_items": sale_items,
            "purchase": purchase,
            "sale": sale,
        }



    def assign_test_df(
            self,
            data: dict[str, pd.DataFrame],
    ) -> dict[str, pd.DataFrame]:
        valid_products = data["products"].loc[
            data["products"]["exception"].isna()
        ].drop(columns="exception")

        valid_stakeholders = data["stake_holders"].loc[
            data["stake_holders"]["exception"].isna()
        ].drop(columns="exception")

        valid_items = data["items"].loc[
            data["items"]["exception"].isna()
        ].drop(columns="exception")

        valid_transactions = data["transactions"].loc[
            data["transactions"]["exception"].isna()
        ].drop(columns="exception")

        valid_data = {
            "products": valid_products,
            "stake_holders": valid_stakeholders,
            "items": valid_items,
            "transactions": valid_transactions,
        }

        return self.assign_valid_df(valid_data)

