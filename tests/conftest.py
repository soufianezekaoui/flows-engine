from app.schemas.invoice import Invoice


def make(**kw) -> Invoice:
    base = dict(invoice_id="FAC-1", erp="SAP", legal_entity="FR01", supplier_id="S1",
                document_type="INVOICE", currency="EUR", contract_currency="EUR",
                amount_ht=100, vat_rate=20, vat_amount=20, amount_ttc=120)
    base.update(kw)
    return Invoice(**base)
