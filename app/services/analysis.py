from app.schemas.invoice import Invoice
from app.services.rules import currency, document_type, duplicates, vat

BATCH_RULES = [duplicates.check]
INVOICE_RULES = [vat.check, currency.check, document_type.check]


def analyze_batch(invoices: list[Invoice]) -> dict:
    findings = []
    for rule in BATCH_RULES:
        findings.extend(rule(invoices))
    for inv in invoices:
        for rule in INVOICE_RULES:
            findings.extend(rule(inv))
    return {"analyzed_count": len(invoices), "findings": [f.model_dump(mode="json") for f in findings]}
