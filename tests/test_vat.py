import pytest
from app.services.rules import vat
from tests.conftest import make


def by_rule(inv):
    return {f.rule_id: f for f in vat.check(inv)}


def test_nominal_pass():
    assert all(f.status == "PASS" for f in vat.check(make()))


def test_wrong_vat_is_anomaly_with_expected_observed():
    f = by_rule(make(amount_ht=1000, vat_amount=100, amount_ttc=1100))["VAT_AMOUNT"]
    assert f.status == "ANOMALY" and f.expected == "200" and f.observed == "100"


@pytest.mark.parametrize("ttc,status", [("120.01", "PASS"), ("120.02", "PASS"), ("120.03", "ANOMALY")])
def test_tolerance_boundaries(ttc, status):
    assert by_rule(make(amount_ttc=float(ttc)))["TTC_AMOUNT"].status == status


def test_float_precision_not_an_issue():
    assert by_rule(make(amount_ht=0.1, vat_rate=20, vat_amount=0.02, amount_ttc=0.12))["VAT_AMOUNT"].status == "PASS"


def test_missing_ht_not_checked_never_pass():
    assert {f.status for f in vat.check(make(amount_ht=None))} == {"NOT_CHECKED"}


def test_missing_rate_only_blocks_vat_check():
    r = by_rule(make(vat_rate=None))
    assert r["VAT_AMOUNT"].status == "NOT_CHECKED" and r["TTC_AMOUNT"].status == "PASS"


def test_zero_rate_is_valid_value():
    assert by_rule(make(vat_rate=0, vat_amount=0, amount_ttc=100))["VAT_AMOUNT"].status == "PASS"


def test_negative_amounts_credit_note():
    assert all(f.status == "PASS" for f in vat.check(make(amount_ht=-500, vat_amount=-100, amount_ttc=-600)))
