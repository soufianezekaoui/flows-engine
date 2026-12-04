# Financial Data Quality Engine

Moteur de contrôles financiers **déterministes et explicables**,
développé avec **Python 3.11** et **FastAPI**, accompagné d'un tableau
de bord web.

> Projet fictif et indépendant de tout code propriétaire.

## Démarrage

### 1. Créer et activer l'environnement virtuel

**Linux / macOS :**

```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows --- PowerShell :**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows --- Invite de commandes (cmd) :**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

### 2. Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### 3. Exécuter les tests

```bash
pytest -q
```

La suite comprend **40 tests** dans la version actuelle du projet.

### 4. Lancer l'application

```bash
uvicorn app.main:app --reload
```

Une fois le serveur démarré :

- Tableau de bord : <http://127.0.0.1:8000/>
- Documentation interactive de l'API : <http://127.0.0.1:8000/docs>

## API

  --------------------------------------------------------------------------
  Méthode                 Route                   Rôle
  ----------------------- ----------------------- --------------------------
  `GET`                   `/health`               Vérifier l'état du service

  `POST`                  `/analyze`              Analyser un lot de
                                                  factures
                                                  (`{"invoices": [...]}`),
                                                  limité à 5 000 factures

  `GET`                   `/demo/invoices`        Récupérer le jeu de
                                                  données fictif de
                                                  démonstration

  `GET`                   `/ui/`                  Accéder au tableau de bord
  --------------------------------------------------------------------------

### Format de réponse

L'endpoint `/analyze` renvoie la structure suivante :

``` json
{
  "analyzed_count": 0,
  "findings": []
}
```

Le contrat de réponse est conservé afin de préserver la compatibilité
avec les tests existants.

Chaque élément `Finding` contient les champs suivants :

`invoice_id`, `erp`, `legal_entity`, `supplier_id`, `rule_id`,
`rule_version`, `status`, `severity`, `expected`, `observed`, `message`,
`related_erps`.

## Règles de contrôle --- v1.0.0

  -----------------------------------------------------------------------------------------------------
  `rule_id`               Contrôle                                              Statuts possibles
  ----------------------- ----------------------------------------------------- -----------------------
  `DUP_INTER_ERP` /       Détection des doublons à partir de la clé             `ANOMALY` / `PASS`
  `DUP_INTRA_ERP` /       `(invoice_id normalisé, legal_entity, supplier_id)`   
  `DUP_CHECK`                                                                   

  `VAT_AMOUNT`            Vérification de                                       `PASS` / `ANOMALY` /
                          `vat_amount = amount_ht × vat_rate / 100`             `NOT_CHECKED`

  `TTC_AMOUNT`            Vérification de `ttc = amount_ht + vat_amount`        `PASS` / `ANOMALY` /
                                                                                `NOT_CHECKED`

  `CURRENCY_MATCH`        Vérification de `currency == contract_currency`, sans `PASS` / `ANOMALY` /
                          valeur par défaut                                     `NOT_CHECKED`

  `DOC_TYPE_SIGN`         Vérification du signe de `amount_ht` selon le type    `PASS` / `ANOMALY` /
                          `INVOICE` / `CREDIT_NOTE`                             `REVIEW` /
                                                                                `NOT_CHECKED`
  -----------------------------------------------------------------------------------------------------

## Hypothèses et choix de conception

- **Précision monétaire :** les calculs utilisent `Decimal` plutôt que
  l'arithmétique en `float`. Lorsque la donnée d'entrée est un
  flottant, elle est convertie via sa représentation textuelle
  (`str(value)`) avant le calcul.
- **Tolérance :** une tolérance absolue de **0,02**, borne incluse
  (`<=`), est appliquée aux contrôles concernés.
- **Montant attendu :** il n'est pas arrondi avant la comparaison ; la
  tolérance permet de prendre en compte les petits écarts sans masquer
  la valeur calculée.
- **Normalisation :** les champs `invoice_id`, `legal_entity`,
  `supplier_id`, les devises et le type de document sont normalisés
  avec suppression des espaces en début et fin (`strip`) et conversion
  en majuscules. Une chaîne vide est considérée comme une donnée
  absente.
- **Contrôle impossible :** lorsqu'un contrôle ne peut pas être
  effectué faute de données nécessaires, son statut est `NOT_CHECKED`,
  jamais `PASS`. Aucune devise ni valeur manquante n'est inventée.
- **Indépendance TVA / TTC :** les contrôles `VAT_AMOUNT` et
  `TTC_AMOUNT` sont indépendants. L'absence du taux de TVA n'empêche
  pas de vérifier l'égalité `HT + TVA = TTC` lorsque les montants
  nécessaires sont disponibles.
- **Type de document :** un avoir (`CREDIT_NOTE`) avec un montant nul
  ou positif est placé en `REVIEW`. Un type de document inconnu donne
  lieu à `NOT_CHECKED`.
- **Alerte critique :** dans le tableau de bord, cette appellation
  correspond à une anomalie (`ANOMALY`) de sévérité `HIGH`.

## Limites connues

Le projet est réalisé dans le cadre d'un exercice et ne constitue pas
une solution prête pour la production.

- Pas de persistance des données ni d'authentification (voir
  [`docs/SECURITY_COMPLIANCE.md`](docs/SECURITY_COMPLIANCE.md)).
- Pas de conversion de devises.
- Les décisions « Valider / Rejeter » effectuées dans l'interface ne
  sont pas enregistrées.
- La détection des doublons repose sur une clé exacte après
  normalisation ; elle ne détecte pas les variantes floues
  d'identifiant, par exemple `FAC-001` et `FAC001`.

## Documentation complémentaire

- [Architecture et diagrammes UML](docs/ARCHITECTURE.md)
- [Sécurité et conformité](docs/SECURITY_COMPLIANCE.md)
- [Décisions d'architecture (ADR)](docs/ADR.md)
- [Note sur l'utilisation de l'IA](docs/AI_NOTES.md)

## 👨‍💻 Auteur

**Soufiane ZEKAOUI**
- GitHub: [soufianezekaoui](https://github.com/soufianezekaoui)
- LinkedIn: [Soufiane Zekaoui](https://linkedin.com/in/soufiane-zekaoui-445b1b352/)
- Portfolio: [My-Personal-Website](https://soufianezekaoui.github.io/my_soufianeze_portfolio/)

<div align="center">

**Conçu avec ❤️ et Python pour les données financières(FLOWS)**

⭐ Notez ce dépôt si vous l’avez trouvé utile !

</div>

---
