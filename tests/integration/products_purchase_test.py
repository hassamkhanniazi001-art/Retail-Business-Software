import pytest 
import pandas as pd
from regex import F

from management import Company
from utils.exception_handling import *
from utils.helper import NewItemsinfo, OldItemsInfo

@pytest.fixture
def company() -> Company:
    company = Company()
    company.load_data(is_test_data=True)
    return company


@pytest.fixture
def exceptionfull_data(company) -> dict[str, pd.DataFrame]:
    raw = company.read_csv(test_data=True)
    return raw


def test_company_creation(company):
    assert company is not None


def translate_exception(exception:str):
    total_exceptions = [InvalidPrice, InvalidPriceLogic, InvalidAge, InvalidStorageLogic, PaymentError, StorageError, InvalidId, InvalidQuantity]
    total_exceptions_str = [exc.name for exc in total_exceptions]
    if exception in total_exceptions_str:
        return total_exceptions[total_exceptions_str.index(exception)]
    raise ValueError("Exception not found")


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
    

def test_purchase_possible(company):
    for row in company.items_df.itertuples():
        result = company.purchase_possible(
                    items={
                        row.product_id : -1,
                    }
                )
        assert not result[row.product_id], "Negative/Zero quantity has been ignored"

        result = company.purchase_possible(
                    items={
                        row.product_id : 0,
                    }
                )
        assert not result[row.product_id], "Negative/Zero quantity has been ignored"

        result = company.purchase_possible(
            items={
                row.product_id: row.quantity *1000 
            }
        )
        assert isinstance(result[row.product_id], tuple), "Exceeding max_capacity should reseult in return of tuple(new_quantity, max_capacity)"

        result = company.purchase_possible(
            items={
                "wrong_id": row.quantity
            }
        )
        assert result["wrong_id"] is None, "Invalid product Id has been Ignored."
                
        result = company.purchase_possible(
            items={
                row.product_id: row.quantity
            }
        )
        assert result[row.product_id], "Valid purchase should return True"


def test_track_transaction_items_by_transaction_id(company):
    """Tests the track_transaction_items_by_transaction_id method of the Company class for purchase transactions only."""
    wrong_outcome = company.track_transaction_items_by_transaction_id(transaction_id="wrong_id", is_sale=False)
    assert wrong_outcome is None, "Invalid transaction_id should return None"
        
    pur_df = company.transaction_df[company.transaction_df["type"]=="Purchase"]
    for transaction_id in pur_df.index:
        
        pur_item_df = company.items_df[company.items_df['type'] == "Purchase"].drop(columns="type")
        pur_item_df.rename(columns={"unit_price": "purchase_price"}, inplace=True)
        expected_valid = pur_item_df[pur_item_df["transaction_id"]==transaction_id]
        outcome = company.track_transaction_items_by_transaction_id(transaction_id=transaction_id, is_sale=False)
        pd.testing.assert_frame_equal(outcome, expected_valid)

        
# def test_make_purchase(company):
#     purchase_df = company.transaction_df[company.transaction_df['type'] == 'Purchase']
#     purchase_item_df = company.items_df[company.items_df['type'] == "Purchase"]
#     for pur_row in purchase_df.itertuples():
#         for item_row in purchase_item_df.itertuples():
#             # old_items: list[dict[str, OldItemsInfo]] = 
#             company.track_transaction_items_by_transaction_id(transaction_id=pur_row.transaction_id, is_sale=False)
#             company.make_purchase(
#                 supplier_id=pur_row.supplier_id,
#                 input_date_time=pur_row.input_date_time,
#                 payment_method=pur_row.payment_method,

