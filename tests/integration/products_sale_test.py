import pytest
import pandas as pd

from management import Company
from utils.exception_handling import *
from utils.standards import Standards

@pytest.fixture
def company() -> Company:
    company = Company()
    company.load_data(is_test_data=True)
    return company


def test_track_transaction_items_by_transaction_id(company):
    """Tests the track_transaction_items_by_transaction_id method of the Company class
    for sale transactions only."""
    wrong_outcome = company.track_transaction_items_by_transaction_id(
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
        outcome = company.track_transaction_items_by_transaction_id(
            transaction_id=transaction_id, is_sale=True
        )
        pd.testing.assert_frame_equal(outcome, expected_valid)



