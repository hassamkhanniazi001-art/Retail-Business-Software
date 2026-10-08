from pathlib import Path
from typing import Literal

import pandas as pd

from domains.product import Product
from domains.purchase_process import Purchase
from domains.sale_process import Sale
from services.customer_management import CustomerManager
from services.inventory_management import InventoryManager
from services.product_mangement import ProductManager
from services.purchase_items_management import PurchaseItemsManager
from services.purchase_management import PurchaseManager
from services.sale_items_management import SaleItemsManager
from services.sale_management import SaleManager
from services.supplier_management import SupplierManager
from utils.helper import IndividualInfo, NewItemsInfo, OldItemsInfo


StakeholderType = Literal["Customer", "Supplier"]


class Company:
    """Application-level facade for the retail business system."""

    DATA_DIR = Path("data")
    TEST_DATA_DIR = Path("tests/testdata")

    FILE_NAMES = {
        "items": "items.csv",
        "products": "products.csv",
        "stake_holders": "stake_holders.csv",
        "transactions": "transactions.csv",
    }

    def __init__(self) -> None:
        # Service layer
        self.customer_service = CustomerManager()
        self.product_service = ProductManager()
        self.supplier_service = SupplierManager()
        self.inventory_service = InventoryManager()
        self.purchase_service = PurchaseManager()
        self.purchase_items_service = PurchaseItemsManager()
        self.sale_service = SaleManager()
        self.sale_items_service = SaleItemsManager()

        # Domain layer
        self.sale_domain = Sale(
            sale_items_manager=self.sale_items_service,
            sale_manager=self.sale_service,
            inventory_manager=self.inventory_service,
            product_manager=self.product_service,
            customer_manager=self.customer_service,)
        self.purchase_domain = Purchase(
            purchase_items_manager=self.purchase_items_service,
            purchase_manager=self.purchase_service,
            inventory_manager=self.inventory_service,
            product_manager=self.product_service,
            supplier_manager=self.supplier_service,
        )
        self.product_domain = Product(
            inventory=self.inventory_service,
            product=self.product_service
        )

    # ------------------------------------------------------------------
    # Computed / combined views
    # ------------------------------------------------------------------

    @property
    def stakeholders_df(self) -> pd.DataFrame:
        customers = (
            self.customer_service
            .get_total_data()
            .copy()
            .assign(type="Customer")
        )

        suppliers = (
            self.supplier_service
            .get_total_data()
            .copy()
            .assign(type="Supplier")
        )

        customers.index = customers.index.rename("individual_id")
        suppliers.index = suppliers.index.rename("individual_id")

        return pd.concat([customers, suppliers], axis=0)


    @property
    def product_data_df(self) -> pd.DataFrame:
        products = self.product_service.get_total_data().copy()
        inventory = self.inventory_service.get_total_data().copy()

        return products.join(
            inventory,
            how="inner",
            validate="one_to_one",
        )


    @property
    def items_df(self) -> pd.DataFrame:
        purchase_items = (
            self.purchase_items_service
            .get_total_data()
            .copy()
            .rename(columns={"purchase_price": "unit_price"})
            .assign(type="Purchase")
        )

        sale_items = (
            self.sale_items_service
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
            self.purchase_service
            .get_total_data()
            .copy()
            .assign(type="Purchase")
            .rename(columns={"supplier_id": "individual_id"})
        )

        sales = (
            self.sale_service
            .get_total_data()
            .copy()
            .assign(type="Sale")
            .rename(columns={"customer_id": "individual_id"})
        )

        purchases.index = purchases.index.rename("transaction_id")
        sales.index = sales.index.rename("transaction_id")

        return pd.concat([purchases, sales], axis=0)


    # ------------------------------------------------------------------
    # Stakeholder operations
    # ------------------------------------------------------------------

    def add_stakeholder(
        self,
        status: StakeholderType,
        data: IndividualInfo,
    ) -> str:
        given_status = status.capitalize()

        if given_status == "Customer":
            return self.customer_service.add_new_customer(data=data)

        if given_status == "Supplier":
            return self.supplier_service.add_new_suppliers(data=data)

        raise ValueError(
            "status must be either 'Customer' or 'Supplier'"
        )

    # ------------------------------------------------------------------
    # Purchase operations
    # ------------------------------------------------------------------

    def purchase_products(
        self,
        supplier_id,
        input_date_time,
        payment_method,
        old_items: list[dict[str, OldItemsInfo]] | None = None,
        new_items: list[NewItemsInfo] | None = None,
    ) -> dict[str, str] | None:
        return self.purchase_domain.make_purchase(
            supplier_id,
            input_date_time,
            payment_method,
            old_items,
            new_items,
        )

    def purchase_possible(
        self,
        items: dict[str, int],
    ) -> dict[str, bool | None | tuple[int, int]]:
        return self.purchase_domain.purchase_possible(items)

    # ------------------------------------------------------------------
    # Sale operations
    # ------------------------------------------------------------------

    def sale_possible(
        self,
        items: dict[str, int],
    ) -> dict[str, bool | None | int]:
        return self.sale_domain.sale_possible(items)

    def make_sale(
        self,
        customer_id,
        payment_method,
        input_date_time,
        items: dict[str, int],
    ):
        return self.sale_domain.make_sale(
            customer_id,
            payment_method,
            input_date_time,
            items,
        )

    # ------------------------------------------------------------------
    # Transaction item lookup
    # ------------------------------------------------------------------

    def track_transaction_items(
        self,
        transaction_id: str,
        is_sale: bool = True,
                ):
        """Returns the df of transaction_items with given transaction_id

        Parameters
        ----------
        * is_sale : bool = if set True then company will find for sale_items
        if set False company will find for purchase_items.
        * transaction_id : str = transaction id refers to the transaction id
        on the basis of which searching will be made
        """
        if is_sale:
            return self.sale_items_service.track_items_by_transaction_id(
                transaction_id
            )

        return self.purchase_items_service.track_items_by_transaction_id(
            transaction_id
        )

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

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
    def _normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        df.columns = df.columns.astype(str).str.strip()

        for column in df.select_dtypes(include="object"):
            df[column] = df[column].str.strip()

        return df


    @classmethod
    def read_csv(
        cls,
        test_data: bool = False,
    ) -> dict[str, pd.DataFrame]:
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

            df = pd.read_csv(
                path,
                skipinitialspace=True,
            )

            data[key] = cls._normalize_dataframe(df)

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

        for key, df in datasets.items():
            df.to_csv(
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

        self.sale_service.take_data(
            data["sale"].set_index("transaction_id")
        )
        self.product_service.take_data(
            data["products"].set_index("product_id")
        )
        self.purchase_service.take_data(
            data["purchase"].set_index("transaction_id")
        )
        self.customer_service.take_data(
            data["customers"].set_index("customer_id")
        )
        self.supplier_service.take_data(
            data["suppliers"].set_index("supplier_id")
        )
        self.purchase_items_service.take_data(
            data["purchase_items"].set_index("transaction_item_id")
        )
        self.sale_items_service.take_data(
            data["sale_items"].set_index("transaction_item_id")
        )
        self.inventory_service.take_data(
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



    @staticmethod
    def assign_test_df(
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

        return Company.assign_valid_df(valid_data)