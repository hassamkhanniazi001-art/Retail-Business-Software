from typing import cast

from services.supplier_management import SupplierManager
from services.product_mangement import ProductManager
from services.inventory_management import InventoryManager
from services.purchase_items_management import PurchaseItemsManager
from services.purchase_management import PurchaseManager
from utils.helper import NewItemsInfo, OldItemsInfo
from utils.exception_handling import InvalidId


class Purchase:
    """
    Domain-level coordinator for purchase operations.

    ```
    Responsibilities:
    - Validate purchase-related business rules.
    - Coordinate purchase, product, inventory, supplier and item services.
    - Execute the complete purchase workflow.

    This class should not directly manipulate DataFrames or persistence details.
    """
    def __init__(
            self,
            purchase_items_manager: PurchaseItemsManager,
            purchase_manager: PurchaseManager,
            inventory_manager: InventoryManager,
            product_manager: ProductManager,
            supplier_manager: SupplierManager,
    ):
        self.purchase_items_manager = purchase_items_manager
        self.purchase_manager = purchase_manager
        self.inventory_manager = inventory_manager
        self.product_manager = product_manager
        self.supplier_manager = supplier_manager


    @property
    def items_df(self):
        return self.purchase_items_manager.get_total_data()

    @property
    def transaction_df(self):
        return self.purchase_manager.get_total_data()


    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _validate_supplier(self, supplier_id: str) -> None:
        if not self.supplier_manager.check_id(supplier_id):
            raise InvalidId(f"Supplier ID ({supplier_id}) is not valid.")


    def _validate_new_items(
        self,
        items: list[NewItemsInfo],
    ) -> None:
        for item in items:
            self.purchase_items_manager.validate_items(
                quantity=item["quantity"],
                price=item["purchase_price"],
                is_new=True,
            )

            self.product_manager.validate_product(
                sale_price=item["sale_price"],
                purchase_price=item["purchase_price"],
            )

            self.inventory_manager.validate_for_inventory(
                quantity=item["quantity"],
                max_capacity=item["max_capacity"],
                reorder_level=item["reorder_level"],
                is_new=True
            )


    def _validate_old_items(
        self,
        items: list[dict[str, OldItemsInfo]],
    ) -> None:
        for item in items:
            product_id, product_info = next(iter(item.items()))

            self.purchase_items_manager.validate_items(
                quantity=product_info["quantity"],
                price=product_info["purchase_price"],
                is_new=False,
            )

            self.product_manager.validate_product(
                sale_price=product_info["sale_price"],
                purchase_price=product_info["purchase_price"],
                product_id=product_id,
            )

            self.inventory_manager.validate_for_inventory(
                is_new=False,
                quantity=product_info["quantity"],
            )


    def validate_purchase(
        self,
        supplier_id: str,
        payment_method: str,
        new_items: list[NewItemsInfo] | None = None,
        old_items: list[dict[str, OldItemsInfo]] | None = None,
    ) -> None:
        """
        Validate all business rules required to make a purchase.

        Raises
        ------
        Relevant domain/service exceptions when any purchase rule fails.
        """

        self._validate_supplier(supplier_id)

        self.purchase_manager.validate_transaction(
            payment_method=payment_method,
        )

        if new_items:
            self._validate_new_items(new_items)

        if old_items:
            self._validate_old_items(old_items)

    # ------------------------------------------------------------------
    # Purchase execution
    # ------------------------------------------------------------------

    def _purchase_new_products(
        self,
        transaction_id: str,
        items: list[NewItemsInfo],
    ) -> dict[str, str]:
        """
        Create products, inventory records and purchase-item records
        for newly introduced products.

        Returns
        -------
        dict[str, str]
            Mapping of product name to assigned product ID.
        """

        product_ids: dict[str, str] = {}

        for item in items:
            product_id = self.product_manager.add_new_product(
                product_name=item["product_name"],
                category=item["category"],
                sale_price=item["sale_price"],
                purchase_price=item["purchase_price"],
            )

            self.inventory_manager.add_product(
                product_id=product_id,
                quantity=item["quantity"],
                max_capacity=item["max_capacity"],
                reorder_level=item["reorder_level"],
            )

            self.purchase_items_manager.add_purchase_item(
                transaction_id=transaction_id,
                product_id=product_id,
                product_name=item["product_name"],
                purchase_price=item["purchase_price"],
                quantity=item["quantity"],
            )

            product_ids[item["product_name"]] = product_id

        return product_ids


    def _purchase_old_products(
        self,
        transaction_id: str,
        items: list[dict[str, OldItemsInfo]],
    ) -> None:
        """
        Add purchased quantities for existing products.
        """

        for item in items:
            product_id, product_info = next(iter(item.items()))

            product_data = self.product_manager.get_product_data(product_id)

            self.purchase_items_manager.add_purchase_item(
                transaction_id=transaction_id,
                product_id=product_id,
                product_name=product_data["product_name"],
                purchase_price=product_info["purchase_price"],
                quantity=product_info["quantity"],
            )

            self.product_manager.update_pro_data(
                product_id=product_id,
                new_cost=product_info["purchase_price"],
                new_sale=product_info["sale_price"],
            )

            self.inventory_manager.update_data(
                product_id=product_id,
                pur_quantity=product_info["quantity"],
            )

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------


    def purchase_possible(
        self,
        items: dict[str, int],
    ) -> dict[str, bool | None | tuple[int, int]]:
        """
        Check whether requested quantities can be purchased.

        Returns
        -------
        True
            Quantity can be added without exceeding capacity.

        False
            Requested quantity is zero or negative.

        (new_quantity, max_capacity)
            Requested quantity exceeds available capacity.

        None
            Product does not exist.
        """

        result: dict[str, bool | None | tuple[int, int]] = {}
        for product_id, quantity in items.items():
            if not self.product_manager.check_id(product_id):
                result[product_id] = None
                continue
            else:
                inventory = self.inventory_manager.get_product_data(product_id)
                inventory = cast(dict[str, int], inventory)
                if quantity <= 0:
                    result[product_id] = False
                    continue


                new_quantity = inventory["quantity"] + quantity
                max_capacity = inventory["max_capacity"]

                if new_quantity > max_capacity:
                    result[product_id] = (
                        new_quantity,
                        max_capacity,
                    )
                else:
                    result[product_id] = True

        return result

    # ------------------------------------------------------------------
    # Public domain operation
    # ------------------------------------------------------------------

    def make_purchase(
        self,
        supplier_id: str,
        input_date_time,
        payment_method: str,
        old_items: list[dict[str, OldItemsInfo]] | None = None,
        new_items: list[NewItemsInfo] | None = None,
    ) -> dict[str, str] | None:
        """
        Execute a complete purchase.

        Workflow:
        1. Validate supplier and purchase data.
        2. Create purchase transaction.
        3. Process existing products.
        4. Process new products.
        5. Return IDs of newly created products.
        """

        if not old_items and not new_items:
            return None

        self.validate_purchase(
            supplier_id=supplier_id,
            payment_method=payment_method,
            new_items=new_items,
            old_items=old_items,
        )

        transaction_id = self.purchase_manager.add_purchase(
            supplier_id=supplier_id,
            payment_method=payment_method,
            input_date_time=input_date_time,
        )

        if old_items:
            self._purchase_old_products(
                transaction_id=transaction_id,
                items=old_items,
            )

        if new_items:
            return self._purchase_new_products(
                transaction_id=transaction_id,
                items=new_items,
            )

        return None
