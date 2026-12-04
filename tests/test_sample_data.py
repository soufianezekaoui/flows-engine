import json
from pathlib import Path

from app.schemas.invoice import InvoiceBatch
from app.services.analysis import analyze_batch

DATA = Path(__file__).resolve().parents[1] / "data" / "invoices.json"


def result():
    batch = InvoiceBatch(**json.loads(DATA.read_text(encoding="utf-8")))
    return analyze_batch(batch.invoices)


def pick(res, inv, rule, erp="SAP", entity="FR01", supplier="SUP100"):
    return [f for f in res["findings"] if (f["invoice_id"], f["rule_id"], f["erp"], f["legal_entity"], f["supplier_id"])
            == (inv, rule, erp, entity, supplier)]


def test_only_one_real_cross_erp_duplicate():
    res = result()
    inter = [f for f in res["findings"] if f["rule_id"] == "DUP_INTER_ERP"]
    assert {(f["erp"]) for f in inter} == {"SAP", "SAGE"} and len(inter) == 2
    assert pick(res, "FAC-001", "DUP_CHECK", entity="FR02")
    assert pick(res, "FAC-001", "DUP_CHECK", supplier="SUP200")


def test_expected_statuses():
    r = result()
    assert pick(r, "FAC-002", "VAT_AMOUNT")[0]["status"] == "ANOMALY"
    assert pick(r, "FAC-003", "TTC_AMOUNT")[0]["status"] == "PASS"
    assert pick(r, "FAC-004", "CURRENCY_MATCH")[0]["status"] == "ANOMALY"
    assert pick(r, "FAC-005", "CURRENCY_MATCH")[0]["status"] == "NOT_CHECKED"
    assert pick(r, "FAC-006", "CURRENCY_MATCH")[0]["status"] == "NOT_CHECKED"
    assert pick(r, "FAC-007", "DOC_TYPE_SIGN")[0]["status"] == "ANOMALY"
    assert pick(r, "AV-001", "DOC_TYPE_SIGN")[0]["status"] == "PASS"
    assert pick(r, "AV-002", "DOC_TYPE_SIGN")[0]["status"] == "REVIEW"
    assert pick(r, "FAC-008", "VAT_AMOUNT")[0]["status"] == "NOT_CHECKED"
    assert pick(r, "FAC-009", "VAT_AMOUNT")[0]["status"] == "NOT_CHECKED"
    assert pick(r, "FAC-009", "TTC_AMOUNT")[0]["status"] == "PASS"
