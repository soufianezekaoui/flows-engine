from collections import defaultdict

from app.schemas.finding import Finding, Severity, Status
from app.schemas.invoice import Invoice
from app.services.rules.base import clean, finding

VERSION = "1.0.0"


def _key(inv: Invoice) -> tuple:
    return (clean(inv.invoice_id), clean(inv.legal_entity), clean(inv.supplier_id))


def check(invoices: list[Invoice]) -> list[Finding]:
    groups: dict[tuple, list[int]] = defaultdict(list)
    for idx, inv in enumerate(invoices):
        groups[_key(inv)].append(idx)

    out: dict[int, list[Finding]] = {i: [] for i in range(len(invoices))}
    for members in groups.values():
        erps = sorted({clean(invoices[i].erp) or "?" for i in members})
        for i in members:
            inv = invoices[i]
            same_erp = sum(1 for j in members if clean(invoices[j].erp) == clean(inv.erp))
            if len(erps) > 1:
                out[i].append(finding(
                    inv, "DUP_INTER_ERP", VERSION, Status.ANOMALY,
                    "Même clé (facture, entité, fournisseur) présente dans plusieurs ERP.",
                    Severity.HIGH, observed=f"{len(members)} occurrences", related_erps=erps))
            if same_erp > 1:
                out[i].append(finding(
                    inv, "DUP_INTRA_ERP", VERSION, Status.ANOMALY,
                    "Même clé répétée dans le même ERP.",
                    Severity.MEDIUM, observed=f"{same_erp} occurrences dans {inv.erp}",
                    related_erps=erps))
            if not out[i]:
                out[i].append(finding(inv, "DUP_CHECK", VERSION, Status.PASS,
                                      "Aucun doublon pour cette clé."))
    return [f for i in range(len(invoices)) for f in out[i]]
