import pytest
import pandas as pd

from management import Company
from utils.exception_handling import *
from utils.helper import NewItemsInfo, OldItemsInfo
from utils.standards import Standards


@pytest.fixture
def company() -> Company:
    company = Company()
    company.load_data(is_test_data=True)
    return company


def test_data_loading(company):
    assert isinstance(company.product_data_df, pd.DataFrame)
    assert isinstance(company.stake_holders_df, pd.DataFrame)
    assert isinstance(company.items_df, pd.DataFrame)
    assert isinstance(company.transaction_df, pd.DataFrame)

    assert not company.stake_holders_df.empty
    assert not company.items_df.empty
    assert not company.product_data_df.empty
    assert "exception" not in company.product_data_df.columns
    assert "exception" not in company.transaction_df.columns
    assert "exception" not in company.stake_holders_df.columns
    assert "exception" not in company.items_df.columns


def test_track_transaction_items_by_transaction_id(company):
    """Tests the track_transaction_items_by_transaction_id method of the Company class for purchase transactions only."""
    wrong_outcome = company.track_transaction_items_by_transaction_id(transaction_id="wrong_id", is_sale=False)
    assert wrong_outcome is None, "Invalid transaction_id should return None"

    pur_df = company.transaction_df[company.transaction_df["type"] == "Purchase"]
    for transaction_id in pur_df.index:
        pur_item_df = company.items_df[company.items_df['type'] == "Purchase"].drop(columns="type")
        pur_item_df.rename(columns={"unit_price": "purchase_price"}, inplace=True)
        expected_valid = pur_item_df[pur_item_df["transaction_id"] == transaction_id]
        outcome = company.track_transaction_items_by_transaction_id(transaction_id=transaction_id, is_sale=False)
        pd.testing.assert_frame_equal(outcome, expected_valid)



class TestPurchasePossible:
    @pytest.mark.parametrize("quantity", [-10, 0])
    def test_invalid_quantity_case(self, company, quantity):
        pro_id = company.items_df[company.items_df['type'] == 'Purchase']["product_id"][0]
        result = company.purchase_possible(
                    items={
                        pro_id : quantity,
                     }
                )
        assert result[pro_id] is False, "Invalid quantity should return False"
        result = company.purchase_possible(
            items={
                pro_id: 10000
            }
            )
        assert isinstance(result[pro_id], tuple), "Exceeding max_capacity should result in return of tuple(new_quantity, max_capacity)"


    def test_invalid_id_case(self, company):
        result = company.purchase_possible(
            items={
               "wrong_id": 12
            }
            )
        assert result["wrong_id"] is None, "Invalid product ID has been Ignored."


    def test_valid_case(self, company):
        pro_id = company.items_df[company.items_df['type'] == 'Purchase']["product_id"][0]
        pro_quantity = company.items_df[company.items_df['type'] == 'Purchase']["quantity"][0]
        result = company.purchase_possible(
            items={
                 pro_id : pro_quantity
                }
            )
        assert result[pro_id], "Valid purchase should return True"



    def test_tuple_case(self, company):
        for row in company.items_df.itertuples():
            given_quantity = row.quantity * 1000
            original_quantity = company.product_data_df.loc[row.product_id, "quantity"]
            expected_quantity = given_quantity + original_quantity
            max_capacity = company.product_data_df.loc[row.product_id, "max_capacity"]
            result = company.purchase_possible(
                items={
                    row.product_id: given_quantity
                }
            )
            assert result[row.product_id] == (expected_quantity, max_capacity)



class TestPurchaseOldProducts:
        @pytest.fixture(autouse=True)
        def setup(self, company):
            self.transaction_id : str = company.transaction_df[
                    company.transaction_df['type'] == 'Purchase'
                    ].index[0]

            self.pur_items_df = company.track_transaction_items_by_transaction_id(
                transaction_id=self.transaction_id, is_sale=False
                )
            self.payment_method : str= Standards().payment_methods[0]
            self.product_id : str = company.product_data_df.index[0]
            self.valid_raw_old_item_info : OldItemsInfo = OldItemsInfo(
                quantity=100,
                purchase_price=500,
                sale_price=600
            )
            self.valid_full_old_items : list[dict[str, OldItemsInfo]] = [
                {self.product_id : self.valid_raw_old_item_info}
            ]


        def test_valid(self, company):
            old_item_info : OldItemsInfo = self.valid_raw_old_item_info.copy()
            full_item_data: list[dict[str, OldItemsInfo]] = self.valid_full_old_items
            set_quantity = old_item_info["quantity"]
            set_sale = old_item_info["sale_price"]
            previous_quantity = company.product_data_df.loc[self.product_id, "quantity"]
            expected_quantity = set_quantity + previous_quantity
            company._purchase_old_products(
                self.transaction_id, payment_method=self.payment_method, items=full_item_data
            )
            resulted = company.product_data_df.loc[self.product_id, "quantity"]
            assert resulted == expected_quantity, "Quantity should be increased as expected."
            resulted_sale = company.product_data_df.loc[self.product_id, "sale_price"]
            assert resulted_sale == set_sale, "Sale price is not set as expected."


        def test_basic_parameters(self, company):
            with pytest.raises(InvalidId):
                company._purchase_old_products(
                        transaction_id="test_transaction_id",
                        items=self.valid_full_old_items.copy(),
                        payment_method=self.payment_method
                    )
            with pytest.raises(PaymentError):
                company._purchase_old_products(
                    transaction_id=self.transaction_id,
                    items=self.valid_full_old_items.copy(),
                    payment_method="Invalid test Payment method"
                )


        def test_invalid_old_item_parameters(self, company):
            with pytest.raises(InvalidId):
                info : OldItemsInfo = self.valid_raw_old_item_info.copy()
                old_items: list[dict[str, OldItemsInfo]] = [
                    {
                    "Invalid test ID" : info
                    }
                ]
                company._purchase_old_products(
                    items=old_items,
                    transaction_id=self.transaction_id,
                    payment_method=self.payment_method
                                              )


        def test_invalid_prices(self, company):
            with pytest.raises(InvalidPrice):
                info: OldItemsInfo = self.valid_raw_old_item_info.copy()
                info["sale_price"] = -100
                old_items_ii: list[dict[str, OldItemsInfo]] = [
                    {
                    self.product_id : info
                    }
                ]
                company._purchase_old_products(
                    transaction_id=self.transaction_id,
                    items=old_items_ii,
                    payment_method=self.payment_method
                        )

            with pytest.raises(InvalidPriceLogic):
                info: OldItemsInfo = self.valid_raw_old_item_info.copy()
                info["sale_price"] = info["purchase_price"]
                old_items: list[dict[str, OldItemsInfo]] = [
                    {
                    self.product_id : info
                    }
                ]
                company._purchase_old_products(
                    transaction_id=self.transaction_id,
                    payment_method=self.payment_method,

                    items=old_items
                )



class TestPurchaseNewProducts:
    @pytest.fixture(autouse=True)
    def setup(self, company):
        self.transaction_id : str= company.transaction_df[
                company.transaction_df['type'] == 'Purchase'
                ].index[0]
        self.payment_method = Standards().payment_methods[0]
        self.valid_new_item_info: NewItemsInfo = NewItemsInfo(
                quantity=100,
                purchase_price=500,
                sale_price=600,
                max_capacity=200,
                reorder_level=40,
                product_name="Random Test Product",
                category="Test Category"
            )


    def test_valid_case(self, company):
        given_name = self.valid_new_item_info["product_name"]
        given_quantity = self.valid_new_item_info["quantity"]
        given_sale_price = self.valid_new_item_info["sale_price"]
        given_max_capacity = self.valid_new_item_info["max_capacity"]
        new_item: list[NewItemsInfo] = [self.valid_new_item_info.copy()]
        product_name_id_dict = company._purchase_new_products(
            transaction_id=self.transaction_id, payment_method=self.payment_method,
            items=new_item
        )
        got_name = [name for name in product_name_id_dict.keys()]
        product_id :str = product_name_id_dict[given_name]
        got_quantity = company.product_data_df.loc[product_id, "quantity"]
        got_max_capacity = company.product_data_df.loc[product_id, "max_capacity"]
        got_sale_price = company.product_data_df.loc[product_id, "sale_price"]
        assert given_name in company.product_data_df.loc[product_id, "product_name"], "Given name is not saved in DataFrames."
        assert product_id in company.product_data_df.index, "Received Product ID is not saved in DataFrame."
        assert len(got_name) == 1 , f"Result length ({len(got_name)}) is not as expected"
        assert given_name==got_name[0], "Names do not match"
        assert given_quantity==got_quantity, "Quantities don't match"
        assert given_sale_price==got_sale_price, "Sale prices don't match"
        assert given_max_capacity == got_max_capacity, "Max capacity doesn't match"


    def test_invalid_id(self, company):
        items : NewItemsInfo = self.valid_new_item_info.copy()
        with pytest.raises(InvalidId):
            company._purchase_new_products(
                transaction_id="Invalid test ID", items=[items], payment_method=self.payment_method
            )

        with pytest.raises(PaymentError):
            company._purchase_new_products(
                transaction_id=self.transaction_id, items=[items], payment_method="Invalid test payment method"
            )


    @pytest.mark.parametrize("price_modifier",[
                             lambda item :item.__setitem__("purchase_price", 0),
                             lambda item: item.__setitem__("sale_price", -100),
                                ]
                             )
    def test_invalid_items_prices(self, company, price_modifier):
        with pytest.raises(InvalidPrice):
            new_item:NewItemsInfo = self.valid_new_item_info.copy()
            price_modifier(new_item)
            company._purchase_new_products(
                transaction_id=self.transaction_id, items=[new_item], payment_method=self.payment_method
            )

    def test_invalid_price_logic(self, company):
        with pytest.raises(InvalidPriceLogic):
            new_item:NewItemsInfo = self.valid_new_item_info.copy()
            new_item["purchase_price"] *= 100
            company._purchase_new_products(
                transaction_id=self.transaction_id, items=[new_item], payment_method=self.payment_method
            )
    @pytest.mark.parametrize(
        "item_modifier",[
            lambda item: item.__setitem__("max_capacity", 0),
            lambda item: item.__setitem__("reorder_level", -10),
            lambda item: (
                    item.__setitem__("max_capacity", 20),
                    item.__setitem__("reorder_level", 30),
            ),
        ])
    def test_invalid_storage(self, company, item_modifier):
        with pytest.raises(InvalidStorageLogic):
            new_item : NewItemsInfo= self.valid_new_item_info.copy()
            item_modifier(new_item)
            company._purchase_new_products(
                transaction_id=self.transaction_id, items=[new_item], payment_method=self.payment_method
            )


class TestMakePurchase:
    @pytest.fixture(autouse=True)
    def setup(self, company):
        self.transaction_id: str = company.transaction_df[
            company.transaction_df['type'] == 'Purchase'
            ].index[0]
        self.payment_method = Standards().payment_methods[0]
        self.valid_new_item_info: NewItemsInfo = NewItemsInfo(
            quantity=100,
            purchase_price=500,
            sale_price=600,
            max_capacity=200,
            reorder_level=40,
            product_name="Random Test Product",
            category="Test Category"
        )
        self.valid_old_item_info: OldItemsInfo = OldItemsInfo(
                quantity=100,
                purchase_price=500,
                sale_price=600
            )
        self.supplier_id = company.stake_holders_df[company.stake_holders_df["type"]=="Supplier"].index[0]


    def test_valid_new_items(self, company):
        new_item_1: NewItemsInfo = self.valid_new_item_info.copy()
        new_item_2: NewItemsInfo = self.valid_new_item_info.copy()
        product_1_name = "TestProduct_1"
        product_2_name = "TestProduct_2"
        new_item_1["product_name"] = product_1_name
        new_item_2["product_name"] = product_2_name
        # Recording the data to be provided
        quantity = self.valid_new_item_info["quantity"]
        purchase_price = self.valid_new_item_info["purchase_price"]
        sale_price = self.valid_new_item_info["sale_price"]
        total_items = [new_item_1, new_item_2]
        resulted_dict = company.make_purchase(
            supplier_id=self.supplier_id, input_date_time="23-2-2026", payment_method=self.payment_method,
        new_items=total_items,)
        assert isinstance(resulted_dict, dict) and len(resulted_dict) == 2, "Result must be dict of len 2"
        assert product_1_name in resulted_dict and product_2_name in resulted_dict, "Result is not containing the product name as given."
        # Recording the data after purchasing
        product_1_id = resulted_dict[product_1_name]
        product_2_id = resulted_dict[product_2_name]
        result_1 = company.product_data_df.loc[product_1_id]
        result_2 = company.product_data_df.loc[product_2_id]
        assert result_1["purchase_price"]==purchase_price and result_2["purchase_price"]==purchase_price, "Purchase price is not saved as provided."
        assert result_1["sale_price"]==sale_price and result_2["sale_price"]==sale_price, "Sale price is not saved as provided."
        assert result_1["quantity"]==quantity and result_2["quantity"]==quantity, "Quantity is not saved as provided."


    def test_valid_old_items(self, company):
        old_item_1: OldItemsInfo = self.valid_old_item_info.copy()
        old_item_2: OldItemsInfo = self.valid_old_item_info.copy()
        product_1_id = company.product_data_df.index[0]
        product_2_id = company.product_data_df.index[1]
        item_1_data :dict[str, OldItemsInfo] = {product_1_id : old_item_1}
        item_2_data : dict[str, OldItemsInfo] = {product_2_id : old_item_2}
        total_items : list[dict[str, OldItemsInfo]] = [item_1_data, item_2_data]
        given_quantity_1 = self.valid_old_item_info["quantity"]
        given_quantity_2 = self.valid_old_item_info["quantity"]
        previous_quantity_1 = company.product_data_df.loc[product_1_id, "quantity"]
        previous_quantity_2 = company.product_data_df.loc[product_2_id, "quantity"]
        expected_quantity_1 = given_quantity_1+previous_quantity_1
        expected_quantity_2 = given_quantity_2+previous_quantity_2
        purchase_price = self.valid_old_item_info["purchase_price"]
        sale_price = self.valid_old_item_info["sale_price"]
        company.make_purchase(supplier_id=self.supplier_id, input_date_time="23-2-2026", payment_method=self.payment_method,
                              old_items=total_items)
        # Recording the change
        result_1 = company.product_data_df.loc[product_1_id]
        result_2 = company.product_data_df.loc[product_2_id]
        assert result_1["quantity"]==expected_quantity_1, "Quantity 1 is not saved as provided."
        assert result_2["quantity"]==expected_quantity_2, "Quantity 2 is not saved as provided."
        assert result_1["purchase_price"]==purchase_price and result_1["purchase_price"]==purchase_price, "Purchase price is not saved as provided."
        assert result_1["sale_price"]==sale_price and result_2["sale_price"]==sale_price, "Sale price is not saved as provided."


    def test_both_typed_items(self, company):

        # ________________________NewItemsInfo___________________________________
        new_item_1: NewItemsInfo = self.valid_new_item_info.copy()
        new_item_2: NewItemsInfo = self.valid_new_item_info.copy()
        product_1_name_for_new = "TestProduct_1"
        product_2_name_for_new = "TestProduct_2"
        new_item_1["product_name"] = product_1_name_for_new
        new_item_2["product_name"] = product_2_name_for_new
        expected_quantity_for_new = self.valid_new_item_info["quantity"]
        purchase_price_for_new = self.valid_new_item_info["purchase_price"]
        total_items_new = [new_item_1, new_item_2]

        # ________________________OldItemsInfo_________________________________
        old_item_1: OldItemsInfo = self.valid_old_item_info.copy()
        old_item_2: OldItemsInfo = self.valid_old_item_info.copy()
        product_1_id_for_old = company.product_data_df.index[0]
        product_2_id_for_old = company.product_data_df.index[1]
        item_1_data: dict[str, OldItemsInfo] = {product_1_id_for_old: old_item_1}
        item_2_data: dict[str, OldItemsInfo] = {product_2_id_for_old: old_item_2}
        total_items_old: list[dict[str, OldItemsInfo]] = [item_1_data, item_2_data]
        previous_quantity_1 = company.product_data_df.loc[product_1_id_for_old, "quantity"]
        previous_quantity_2 = company.product_data_df.loc[product_2_id_for_old, "quantity"]
        expected_quantity_1_for_old = self.valid_old_item_info["quantity"] + previous_quantity_1
        expected_quantity_2_for_old = self.valid_old_item_info["quantity"] + previous_quantity_2
        purchase_price_for_old = self.valid_old_item_info["purchase_price"]

        # ________________________Making Purchase_____________________________
        id_data = company.make_purchase(
            supplier_id=self.supplier_id, input_date_time="23-2-2026", payment_method=self.payment_method,
        old_items=total_items_old, new_items=total_items_new)
        assert isinstance(id_data, dict) and len(id_data) == 2, "Result must be dict of len 2"
        assert product_1_name_for_new in id_data and product_2_name_for_new in id_data, "Result is not containing the product name as given."

        # _______________Verifying change due to NewItemsInfo_________________
        product_1_id_for_new = id_data[product_1_name_for_new]
        product_2_id_for_new = id_data[product_2_name_for_new]
        result_1_new = company.product_data_df.loc[product_1_id_for_new]
        result_2_new = company.product_data_df.loc[product_2_id_for_new]
        assert result_1_new["purchase_price"] == purchase_price_for_new and result_2_new[
            "purchase_price"] == purchase_price_for_new, "Purchase price is not saved as provided."
        assert result_1_new["quantity"] == expected_quantity_for_new and result_2_new[
            "quantity"] == expected_quantity_for_new, "Quantity is not saved as provided."

        # ________________Verifying change due to OldItemsInfo__________________
        result_1 = company.product_data_df.loc[product_1_id_for_old]
        result_2 = company.product_data_df.loc[product_2_id_for_old]
        assert result_1["quantity"] == expected_quantity_1_for_old, "Quantity 1 is not saved as provided."
        assert result_2["quantity"] == expected_quantity_2_for_old, "Quantity 2 is not saved as provided."
        assert result_1["purchase_price"] == purchase_price_for_old and result_2[
            "purchase_price"] == purchase_price_for_old, "Purchase price is not saved as provided."

#TODO: have to make a helper method to remove the duplications in different methods of test classes

#TODO: A better way of parameterizing
# @pytest.mark.parametrize(
#     "max_capacity,reorder_level,should_raise",[
#         (0, 40, InvalidStorageLogic),           # Zero capacity
#         (200, -10, InvalidStorageLogic),        # Negative reorder
#         (20, 30, InvalidStorageLogic),          # Reorder > capacity
#         (200, 40, None),                        # Valid case
#     ])

#TODO: have to make the constants capital case like "FIRST_QUANTITY = 10"

