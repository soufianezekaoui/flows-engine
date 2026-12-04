from pydantic import BaseModel, Field

from typing import Optional

MAX_BATCH = 5000  # protection contre le déni de service
_S = dict(min_length=1, max_length=64)
_N = dict(allow_inf_nan=False)  # NaN / Infinity rejetés


class Invoice(BaseModel):
    invoice_id: str = Field(**_S)
    erp: str = Field(**_S)
    legal_entity: str = Field(**_S)
    supplier_id: str = Field(**_S)
    document_type: str = Field(max_length=32)
    currency: Optional[str] = Field(default=None, max_length=8)
    contract_currency: Optional[str] = Field(default=None, max_length=8)
    amount_ht: Optional[float] = Field(default=None, **_N)
    vat_rate: Optional[float] = Field(default=None, **_N)
    vat_amount: Optional[float] = Field(default=None, **_N)
    amount_ttc: Optional[float] = Field(default=None, **_N)

class InvoiceBatch(BaseModel):
    invoices: list[Invoice] = Field(default_factory=list, max_length=MAX_BATCH)
