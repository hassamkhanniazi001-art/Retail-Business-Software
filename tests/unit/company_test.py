import pytest
import pandas as pd


from utils.exception_handling import *
from management import Company

@pytest.fixture
def company():
    return Company()


@pytest.fixture
def exceptionfull_data(company) -> dict[str, pd.DataFrame]:
    raw = company.read_csv(test_data=True)
    return raw


def translate_exception(exception:str):
    total_exceptions = [InvalidPrice, InvalidPriceLogic, InvalidAge, InvalidStorageLogic, PaymentError, StorageError, InvalidId, InvalidQuantity]
    total_exceptions_str = [exc.name for exc in total_exceptions]
    if exception in total_exceptions_str:
        return total_exceptions[total_exceptions_str.index(exception)]
    raise ValueError("Exception not found")


def test_company_creation(company):
    assert company is not None


def test_customer_addition(company, exceptionfull_data):
    cust_data = exceptionfull_data['stake_holders'][exceptionfull_data['stake_holders']['type']=="Customer"]
    for row in cust_data.itertuples():
        if pd.notnull(row.exception):
            exception = translate_exception(row.exception)
            if exception != InvalidId:
                with pytest.raises(exception):
                    company.add_stakeholders(
                        status="Customer",
                        data={
                            "name": row.name,
                            "age": row.age,
                            "address": row.address,
                            "national_id": row.national_id,
                            "phone": row.phone,
                            "email": row.email
                        }
                    )
        else:
            company.add_stakeholders(
                status="Customer",
                data={
                    "name": row.name,
                    "age": row.age,
                    "address": row.address,
                    "national_id": row.national_id,
                    "phone": row.phone,
                    "email": row.email
                }
            )


def test_supplier_addition(company, exceptionfull_data):
        supp_data = exceptionfull_data['stake_holders'][exceptionfull_data['stake_holders']['type']=="Supplier"]
        for row in supp_data.itertuples():
            if pd.notnull(row.exception) :
                exception = translate_exception(row.exception)
                if exception != InvalidId:
                    with pytest.raises(exception):
                        company.add_stakeholders(
                            status="Supplier",
                            data={
                            "name": row.name,
                            "age": row.age,
                            "address": row.address,
                            "national_id": row.national_id,
                            "phone": row.phone,
                            "email": row.email
                        }
                    )
            else:
                company.add_stakeholders(
                        status="Supplier",
                        data={
                        "name": row.name,
                        "age": row.age,
                        "address": row.address,
                        "national_id": row.national_id,
                        "phone": row.phone,
                        "email": row.email
                    }
                )