import pytest
from app.services.rules import document_type as dt
from tests.conftest import make


def one(**kw):
    return dt.check(make(**kw))[0]


@pytest.mark.parametrize("doc,ht,status", [
    ("INVOICE", 100, "PASS"), ("INVOICE", 0, "PASS"), ("INVOICE", -1, "ANOMALY"),
    ("CREDIT_NOTE", -500, "PASS"), ("CREDIT_NOTE", 500, "REVIEW"), ("CREDIT_NOTE", 0, "REVIEW"),
    ("invoice", -1, "ANOMALY"), ("CREDIT_NOTE ", -1, "PASS"),
])
def test_sign_matrix(doc, ht, status):
    assert one(document_type=doc, amount_ht=ht).status == status


def test_unknown_type_explicit_result():
    f = one(document_type="QUOTE")
    assert f.status == "NOT_CHECKED" and "inconnu" in f.message


def test_missing_ht():
    assert one(amount_ht=None).status == "NOT_CHECKED"
