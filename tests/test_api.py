from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)
def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
def test_empty_batch():
    r = client.post("/analyze", json={"invoices": []})
    assert r.status_code == 200
    assert r.json() == {"analyzed_count": 0, "findings": []}


def test_analyze_returns_structured_findings():
    r = client.post("/analyze", json={"invoices": [
        {"invoice_id": "F1", "erp": "SAP", "legal_entity": "FR01", "supplier_id": "S1",
         "document_type": "INVOICE", "currency": "EUR", "contract_currency": "USD",
         "amount_ht": 100, "vat_rate": 20, "vat_amount": 20, "amount_ttc": 120}]})
    body = r.json()
    assert r.status_code == 200 and body["analyzed_count"] == 1
    assert {"rule_id", "rule_version", "status", "message", "erp"} <= set(body["findings"][0])
    assert any(f["rule_id"] == "CURRENCY_MATCH" and f["status"] == "ANOMALY" for f in body["findings"])


def test_invalid_payload_rejected_422():
    bad = {"invoices": [{"invoice_id": "", "erp": "SAP", "legal_entity": "FR01", "supplier_id": "S", "document_type": "INVOICE"}]}
    assert client.post("/analyze", json=bad).status_code == 422


def test_batch_size_limit():
    one = {"invoice_id": "F", "erp": "SAP", "legal_entity": "E", "supplier_id": "S", "document_type": "INVOICE"}
    assert client.post("/analyze", json={"invoices": [one] * 5001}).status_code == 422


def test_security_headers_present():
    h = client.get("/health").headers
    assert "default-src 'self'" in h["content-security-policy"]
    assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY"


def test_demo_endpoint_and_ui_served():
    assert len(client.get("/demo/invoices").json()["invoices"]) == 14
    ui = client.get("/ui/")
    assert ui.status_code == 200 and "Exécuter les contrôles" in ui.text
    assert client.get("/ui/app.js").status_code == 200
