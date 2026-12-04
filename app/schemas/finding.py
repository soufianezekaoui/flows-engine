from enum import Enum
from typing import Optional

from pydantic import BaseModel


class Status(str, Enum):
    PASS = "PASS"
    ANOMALY = "ANOMALY"
    REVIEW = "REVIEW"
    NOT_CHECKED = "NOT_CHECKED"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Finding(BaseModel):
    invoice_id: str
    erp: str
    legal_entity: str
    supplier_id: str
    rule_id: str
    rule_version: str
    status: Status
    severity: Optional[Severity] = None
    expected: Optional[str] = None
    observed: Optional[str] = None
    message: str
    related_erps: list[str] = []
