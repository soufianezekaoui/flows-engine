from app.schemas.invoice import Invoice
def analyze_batch(invoices: list[Invoice]) -> dict:
    # TODO: Implémenter les contrôles définis dans l'énoncé candidat.
    return {"analyzed_count": len(invoices), "findings": []}
