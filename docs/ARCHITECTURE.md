# Architecture et diagrammes UML

Diagrammes en **Mermaid** : rendus nativement par GitHub, versionnés avec le code. Lucidchart : *Insérer → Diagramme sous forme de code → Mermaid* (ou draw.io : *Arrangement → Insérer → Avancé → Mermaid*) pour obtenir une version éditable.

## 1. Contexte (C4 niveau 1)
```mermaid
flowchart LR
  A[Analyste financier] -->|navigateur| S[Financial Data Quality Engine]
  E[ERP SAP / SAGE / autres] -.->|exports JSON| A
  S -->|constats explicables| A
```

## 2. Composants (C4 niveau 3)
```mermaid
flowchart TB
  UI["UI statique<br/>index.html · app.js · style.css"] -->|HTTP JSON| MW[SecurityHeadersMiddleware]
  MW --> R["api/routes.py<br/>POST /analyze · GET /demo/invoices"]
  R -->|validation Pydantic| SC["schemas<br/>Invoice · InvoiceBatch"]
  R --> AN["services/analysis.py<br/>orchestrateur"]
  AN --> DUP[rules/duplicates]
  AN --> VAT[rules/vat]
  AN --> CUR[rules/currency]
  AN --> DOC[rules/document_type]
  DUP & VAT & CUR & DOC --> BASE["rules/base<br/>Decimal · normalisation · fabrique Finding"]
  BASE --> FD["schemas/finding.py<br/>Finding · Status · Severity"]
```

## 3. Séquence : exécuter les contrôles
```mermaid
sequenceDiagram
  actor U as Analyste
  participant UI as Navigateur
  participant API as FastAPI
  participant V as Pydantic
  participant O as analysis.py
  participant R as Règles
  U->>UI: Exécuter les contrôles
  UI->>API: POST /analyze {invoices}
  API->>V: valider (types, longueurs, NaN, max 5000)
  alt payload invalide
    V-->>UI: 422
  else valide
    API->>O: analyze_batch(invoices)
    O->>R: duplicates.check(lot)
    O->>R: vat / currency / document_type (par facture)
    R-->>O: liste de Finding
    O-->>API: {analyzed_count, findings}
    API-->>UI: 200 JSON (+ en-têtes sécurité)
    UI->>UI: cartes + tableau (textContent)
  end
```

## 4. Classes (domaine)
```mermaid
classDiagram
  class Invoice {
    +str invoice_id
    +str erp
    +str legal_entity
    +str supplier_id
    +str document_type
    +str? currency
    +str? contract_currency
    +float? amount_ht
    +float? vat_rate
    +float? vat_amount
    +float? amount_ttc
  }
  class Finding {
    +str invoice_id
    +str erp
    +str rule_id
    +str rule_version
    +Status status
    +Severity? severity
    +str? expected
    +str? observed
    +str message
    +list related_erps
  }
  class Status { <<enumeration>> PASS ANOMALY REVIEW NOT_CHECKED }
  class Severity { <<enumeration>> LOW MEDIUM HIGH }
  class InvoiceBatch { +list~Invoice~ invoices }
  InvoiceBatch "1" o-- "0..5000" Invoice
  Finding --> Status
  Finding --> Severity
  Invoice ..> Finding : produit via les règles
```

## 5. Activité : décision de la règle HT/TVA/TTC
```mermaid
flowchart TD
  S([Facture]) --> M{ht, taux, vat_amount présents ?}
  M -- non --> N1[VAT_AMOUNT = NOT_CHECKED]
  M -- oui --> C1{ |attendu − observé| ≤ 0,02 ?}
  C1 -- oui --> P1[PASS]
  C1 -- non --> A1[ANOMALY HIGH]
  S --> M2{ht, vat_amount, ttc présents ?}
  M2 -- non --> N2[TTC_AMOUNT = NOT_CHECKED]
  M2 -- oui --> C2{ |ht + vat − ttc| ≤ 0,02 ?}
  C2 -- oui --> P2[PASS]
  C2 -- non --> A2[ANOMALY HIGH]
```

## 6. Déploiement cible
```mermaid
flowchart LR
  U[Navigateur] -->|HTTPS| P["Reverse proxy TLS<br/>(Nginx / ingress)"]
  P -->|HTTP interne| C["Conteneur uvicorn<br/>utilisateur non-root"]
  C -.-> L[(Logs sans données financières)]
  CI[GitHub Actions] -->|tests + build| REG[Registre d'images]
  REG --> C
```

## Principes appliqués
- **Séparation des responsabilités** : transport (`api`), contrat (`schemas`), logique (`services/rules`), présentation (`static`).
- **Ouvert/fermé** : une nouvelle règle = un module + une ligne dans `analysis.py`.
- **Fonctions pures** : règles sans effet de bord, donc testables sans mock.
- **Contrat stable** : `rule_id` + `rule_version` permettent l'audit et l'évolution des règles.
