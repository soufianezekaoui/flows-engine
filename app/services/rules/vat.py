from decimal import Decimal

from app.schemas.finding import Finding, Severity, Status
from app.schemas.invoice import Invoice
from app.services.rules.base import finding, fmt, to_decimal

VERSION = "1.0.0"
TOLERANCE = Decimal("0.02")


def _compare(inv: Invoice, rule_id: str, expected: Decimal, observed: Decimal) -> Finding:
    diff = abs(expected - observed)
    if diff <= TOLERANCE:
        return finding(inv, rule_id, VERSION, Status.PASS,
                       f"Écart {fmt(diff)} dans la tolérance de {TOLERANCE}.",
                       expected=fmt(expected), observed=fmt(observed))
    return finding(inv, rule_id, VERSION, Status.ANOMALY,
                   f"Écart {fmt(diff)} supérieur à la tolérance de {TOLERANCE}.",
                   Severity.HIGH, fmt(expected), fmt(observed))


def _missing(inv: Invoice, rule_id: str, names: list[str]) -> Finding:
    return finding(inv, rule_id, VERSION, Status.NOT_CHECKED,
                   "Contrôle impossible, champ(s) manquant(s) : " + ", ".join(names) + ".",
                   Severity.MEDIUM)


def check(inv: Invoice) -> list[Finding]:
    ht, rate = to_decimal(inv.amount_ht), to_decimal(inv.vat_rate)
    vat, ttc = to_decimal(inv.vat_amount), to_decimal(inv.amount_ttc)
    out = []

    miss = [n for n, v in (("amount_ht", ht), ("vat_rate", rate), ("vat_amount", vat)) if v is None]
    out.append(_missing(inv, "VAT_AMOUNT", miss) if miss
               else _compare(inv, "VAT_AMOUNT", ht * rate / 100, vat))

    miss = [n for n, v in (("amount_ht", ht), ("vat_amount", vat), ("amount_ttc", ttc)) if v is None]
    out.append(_missing(inv, "TTC_AMOUNT", miss) if miss
               else _compare(inv, "TTC_AMOUNT", ht + vat, ttc))
    return out
