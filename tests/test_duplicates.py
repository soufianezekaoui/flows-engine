from app.services.rules import duplicates
from tests.conftest import make


def ids(findings):
    return [(f.erp, f.rule_id) for f in findings]


def test_inter_erp_duplicate_keeps_sources():
    res = duplicates.check([make(erp="SAP"), make(erp="SAGE")])
    assert all(f.rule_id == "DUP_INTER_ERP" for f in res)
    assert res[0].related_erps == ["SAGE", "SAP"]


def test_same_invoice_id_different_entity_or_supplier_is_not_duplicate():
    res = duplicates.check([make(), make(legal_entity="FR02"), make(supplier_id="S2")])
    assert {f.rule_id for f in res} == {"DUP_CHECK"}


def test_intra_erp_duplicate():
    res = duplicates.check([make(), make()])
    assert {f.rule_id for f in res} == {"DUP_INTRA_ERP"}


def test_normalization_case_and_spaces():
    res = duplicates.check([make(invoice_id="fac-1 "), make(erp="SAGE")])
    assert all(f.rule_id == "DUP_INTER_ERP" for f in res)


def test_unique_invoice_passes():
    assert duplicates.check([make()])[0].status == "PASS"


def test_mixed_inter_and_intra():
    res = duplicates.check([make(), make(), make(erp="SAGE")])
    sap = [f.rule_id for f in res if f.erp == "SAP"]
    assert sap.count("DUP_INTER_ERP") == 2 and sap.count("DUP_INTRA_ERP") == 2
