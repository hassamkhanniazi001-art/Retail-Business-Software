import pytest
import pandas as pd
import numpy as np

from management import Company
from utils.exception_handling import *
from utils.standards import Standards

@pytest.fixture
def company() -> Company:
    company = Company()
    company.load_data(is_test_data=True)
    return company


def test_track_transaction_items(company):
    """Tests the track_transaction_items method of the Company class
    for sale transactions only."""
    wrong_outcome = company.track_transaction_items(
        transaction_id="wrong_id", is_sale=True
    )
    assert wrong_outcome is None, "Invalid transaction_id should return None"

    sale_df = company.transaction_df[company.transaction_df["type"] == "Sale"]
    for transaction_id in sale_df.index:
        sale_item_df = company.items_df[
            company.items_df['type'] == "Sale"
        ].drop(columns="type")
        sale_item_df.rename(
            columns={"unit_price": "sale_price"},
            inplace=True
        )
        expected_valid = sale_item_df[
            sale_item_df["transaction_id"] == transaction_id
        ]
        outcome = company.track_transaction_items(
            transaction_id=transaction_id, is_sale=True
        )
        pd.testing.assert_frame_equal(outcome, expected_valid)



class TestSalePossible:
    @pytest.mark.parametrize("quantity", [-10, 0])
    def test_invalid_quantity_case(self, company, quantity):
        pro_id = company.items_df[company.items_df["type"] == "Sale"]["product_id"][0]
        result = company.sale_possible({
            pro_id: quantity
        })
        assert  result[pro_id] is False, "Invalid quantity should return False"
        result = company.sale_possible({
            pro_id: 100000
        })
        assert isinstance(result[pro_id], np.int64)

    def test_invalid_id_case(self, company):
        result = company.sale_possible({
            "invalid_test_id":20
        })
        assert result["invalid_test_id"] is None, "Invalid id should return None"

    def test_valid_case(self, company):
        sale_df = company.items_df[company.items_df["type"] == "Sale"]
        pro_id = sale_df["product_id"][0]
        quantity = sale_df["quantity"][0]
        result = company.sale_possible({
            pro_id: quantity
        })
        assert result[pro_id] is True, "Invalid quantity should return True"



class TestMakeSale:
    @pytest.fixture(autouse=True)
    def setup(self, company):
        self.payment_method:str = Standards.payment_methods[0]
        self.customer_id:str = company.stakeholders_df[
            company.stakeholders_df["type"] == "Customer"
        ].index[0]
        self.product_ids:list = list(
            company.items_df[company.items_df["type"] == "Sale"
            ]["product_id"].unique()
        )
        self.items = {
            product_id : company.items_df[
                company.items_df["product_id"]==product_id
            ].iloc[0]["quantity"]
            for product_id in self.product_ids
        }
        self.date = "30-4-2012"


    def test_invalid_customer_id(self, company):
        items = self.items.copy()
        with pytest.raises(InvalidId):
            company.make_sale(
                customer_id="Invalid Test ID",
                input_date_time=self.date,
                payment_method=self.payment_method,
                items=items
            )


    def test_invalid_payment_method(self, company):
        items = self.items.copy()
        with pytest.raises(PaymentError):
            company.make_sale(
                customer_id=self.customer_id,
                input_date_time=self.date,
                payment_method="Invalid Test Payment Method",
            items=items
            )


    @pytest.mark.parametrize("invalid_items",(
        lambda product_id : {product_id: 0},
        lambda product_id : {product_id: -5},
    ))
    def test_invalid_items(self, company, invalid_items):
        with pytest.raises(InvalidQuantity):
            items = invalid_items(self.product_ids[0])
            company.make_sale(
                customer_id=self.customer_id,
                input_date_time="20-9-2025",
                payment_method=self.payment_method,
                items=items
            )

        with pytest.raises(InvalidId):
            items = {"Invalid_product_id": 10}
            company.make_sale(
                customer_id=self.customer_id,
                input_date_time="20-9-2025",
                payment_method=self.payment_method,
                items=items
            )



    def test_valid_case(self, company):
        pro_id_1 = self.product_ids[0]
        pro_id_2 = self.product_ids[1]
        pro_id_3 = self.product_ids[2]
        pro_quant_1 =  (
            company.product_data_df.loc[
            self.product_ids[0], "quantity"
            ]) -5
        pro_quant_2 = (
            company.product_data_df.loc[
            self.product_ids[1], "quantity"
            ]) -10
        pro_quant_3 = (
            company.product_data_df.loc[
                self.product_ids[2], "quantity"
            ])
        expected_quant_1 = 5
        expected_quant_2 = 10
        expected_quant_3 = 0
        items = {
            pro_id_1 : pro_quant_1,
            pro_id_2 : pro_quant_2,
            pro_id_3 : pro_quant_3
        }
        result = company.make_sale(
            customer_id=self.customer_id,
            payment_method=self.payment_method,
            input_date_time="20-9-2025",
            items=items
        )
        assert isinstance(result, str)
        result_df = company.product_data_df.loc[
            [pro_id_1, pro_id_2, pro_id_3], ["quantity"]
        ]
        assert result_df.loc[pro_id_1, "quantity"] == expected_quant_1
        assert result_df.loc[pro_id_2, "quantity"] == expected_quant_2
        assert result_df.loc[pro_id_3, "quantity"] == expected_quant_3



