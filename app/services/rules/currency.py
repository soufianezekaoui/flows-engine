from app.schemas.finding import Finding, Severity, Status
from app.schemas.invoice import Invoice
from app.services.rules.base import clean, finding

VERSION = "1.0.0"
RULE = "CURRENCY_MATCH"


def check(inv: Invoice) -> list[Finding]:
    cur, contract = clean(inv.currency), clean(inv.contract_currency)
    if cur is None:
        return [finding(inv, RULE, VERSION, Status.NOT_CHECKED,
                        "Donnée manquante : currency. Aucune devise n'est supposée.",
                        Severity.MEDIUM, observed=None)]
    if contract is None:
        return [finding(inv, RULE, VERSION, Status.NOT_CHECKED,
                        "Contrôle contractuel impossible : contract_currency manquante.",
                        Severity.MEDIUM, observed=cur)]
    if cur != contract:
        return [finding(inv, RULE, VERSION, Status.ANOMALY,
                        "La devise de la facture diffère de celle du contrat.",
                        Severity.HIGH, expected=contract, observed=cur)]
    return [finding(inv, RULE, VERSION, Status.PASS, "Devises cohérentes.",
                    expected=contract, observed=cur)]
