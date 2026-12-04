from app.services.rules import currency
from tests.conftest import make


def one(**kw):
    return currency.check(make(**kw))[0]


def test_same_currency_pass_even_with_case():
    assert one(currency="eur ", contract_currency="EUR").status == "PASS"


def test_mismatch_anomaly():
    f = one(currency="USD")
    assert f.status == "ANOMALY" and (f.expected, f.observed) == ("EUR", "USD")


def test_missing_currency_no_default():
    f = one(currency=None)
    assert f.status == "NOT_CHECKED" and "currency" in f.message and f.observed is None


def test_missing_contract_currency():
    f = one(contract_currency=None)
    assert f.status == "NOT_CHECKED" and "contract_currency" in f.message


def test_blank_string_is_missing():
    assert one(currency="  ").status == "NOT_CHECKED"
