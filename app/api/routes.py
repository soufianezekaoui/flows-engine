import json
from pathlib import Path

from fastapi import APIRouter

from app.schemas.invoice import InvoiceBatch
from app.services.analysis import analyze_batch

router = APIRouter()
SAMPLE = Path(__file__).resolve().parents[2] / "data" / "invoices.json"

@router.post("/analyze")
def analyze(payload: InvoiceBatch):
    return analyze_batch(payload.invoices)

@router.get("/demo/invoices", response_model=InvoiceBatch, tags=["demo"])
def demo_invoices():
    """Jeu d'essai fictif pour la démonstration du tableau de bord."""
    return json.loads(SAMPLE.read_text(encoding="utf-8"))
