from decimal import Decimal

from app.schemas.finding import Finding, Severity, Status
from app.schemas.invoice import Invoice
from app.services.rules.base import clean, finding, fmt, to_decimal

VERSION = "1.0.0"
RULE = "DOC_TYPE_SIGN"


def check(inv: Invoice) -> list[Finding]:
    doc, ht = clean(inv.document_type), to_decimal(inv.amount_ht)
    if doc not in ("INVOICE", "CREDIT_NOTE"):
        return [finding(inv, RULE, VERSION, Status.NOT_CHECKED,
                        f"Type de document inconnu : {inv.document_type!r}. Types connus : INVOICE, CREDIT_NOTE.",
                        Severity.MEDIUM, observed=inv.document_type)]
    if ht is None:
        return [finding(inv, RULE, VERSION, Status.NOT_CHECKED,
                        "Contrôle impossible : amount_ht manquant.", Severity.MEDIUM)]
    if doc == "INVOICE":
        if ht < 0:
            return [finding(inv, RULE, VERSION, Status.ANOMALY,
                            "Une facture ne doit pas avoir un montant HT négatif.",
                            Severity.HIGH, expected=">= 0", observed=fmt(ht))]
        return [finding(inv, RULE, VERSION, Status.PASS, "Montant HT cohérent pour une facture.",
                        observed=fmt(ht))]
    if ht < 0:
        return [finding(inv, RULE, VERSION, Status.PASS,
                        "Avoir avec montant négatif : autorisé.", observed=fmt(ht))]
    return [finding(inv, RULE, VERSION, Status.REVIEW,
                    "Avoir avec montant positif ou nul : à revoir, sans être jugé erroné.",
                    Severity.LOW, expected="< 0", observed=fmt(ht))]
