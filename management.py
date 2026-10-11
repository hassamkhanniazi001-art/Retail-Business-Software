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
from domains.data_management import DataManager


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
        self.data_manger = DataManager(
            supplier_manager=self.supplier_service,
            customer_manager=self.customer_service,
            product_manager=self.product_service,
            inventory_manager=self.inventory_service,
            sale_manager=self.sale_service,
            purchase_manager=self.purchase_service,
            sale_items_manager=self.sale_items_service,
            purchase_items_manager=self.purchase_items_service,
        )


    # ------------------------------------------------------------------
    # Computed / combined views
    # ------------------------------------------------------------------

    @property
    def stakeholders_df(self) -> pd.DataFrame:
        return self.data_manger.stakeholders_df


    @property
    def product_data_df(self) -> pd.DataFrame:
        return self.data_manger.product_data_df


    @property
    def items_df(self) -> pd.DataFrame:
        return self.data_manger.items_df


    @property
    def transaction_df(self) -> pd.DataFrame:
        return self.data_manger.transaction_df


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



    def read_csv(
        self,
        test_data: bool = False,
    ) -> dict[str, pd.DataFrame]:
        return self.data_manger.read_csv(
            test_data=test_data,
        )


    def save_data(self, test_data: bool = False) -> None:
        self.data_manger.save_data(
            test_data
        )


    # ------------------------------------------------------------------
    # Loading / transformation
    # ------------------------------------------------------------------

    def load_data(self, is_test_data: bool = False) -> None:
        self.load_data(
            is_test_data
        )
