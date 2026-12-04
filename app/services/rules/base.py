from decimal import Decimal
from typing import Optional

from app.schemas.finding import Finding, Severity, Status
from app.schemas.invoice import Invoice


def to_decimal(value: Optional[float]) -> Optional[Decimal]:
    """float -> Decimal via str() pour éviter les artefacts binaires (0.1 + 0.2)."""
    return None if value is None else Decimal(str(value))


def clean(value: Optional[str]) -> Optional[str]:
    """strip + majuscules ; chaîne vide => None (donnée absente)."""
    if value is None:
        return None
    value = value.strip().upper()
    return value or None


def fmt(value: Optional[Decimal]) -> Optional[str]:
    return None if value is None else format(value.normalize(), "f")


def finding(inv: Invoice, rule_id: str, version: str, status: Status, message: str,
            severity: Optional[Severity] = None, expected: Optional[str] = None,
            observed: Optional[str] = None, related_erps: Optional[list[str]] = None) -> Finding:
    return Finding(
        invoice_id=inv.invoice_id, erp=inv.erp, legal_entity=inv.legal_entity,
        supplier_id=inv.supplier_id, rule_id=rule_id, rule_version=version,
        status=status, severity=severity, expected=expected, observed=observed,
        message=message, related_erps=related_erps or [],
    )
