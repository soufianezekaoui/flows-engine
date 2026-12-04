from pydantic import BaseModel, Field
from typing import Optional
class Invoice(BaseModel):
    invoice_id: str
    erp: str
    legal_entity: str
    supplier_id: str
    document_type: str
    currency: Optional[str] = None
    contract_currency: Optional[str] = None
    amount_ht: Optional[float] = None
    vat_rate: Optional[float] = None
    vat_amount: Optional[float] = None
    amount_ttc: Optional[float] = None
class InvoiceBatch(BaseModel):
    invoices: list[Invoice] = Field(default_factory=list)
