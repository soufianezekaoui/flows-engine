# Sécurité et conformité

> Document d'ingénierie pour un projet d'exercice. Les mentions réglementaires sont des **points d'attention**, pas une attestation de conformité.

## 1. Mesures en place
| Risque (OWASP / STRIDE) | Mesure | Où |
|---|---|---|
| Injection de données malformées | Validation Pydantic : longueurs max, types, NaN/Infinity refusés | `schemas/invoice.py` |
| Déni de service (gros lot) | Max 5 000 factures par requête ; à compléter par limite de corps au proxy | `MAX_BATCH` |
| XSS | Aucune insertion HTML : `textContent` uniquement ; CSP `script-src 'self'` sans inline | `app.js`, `core/security.py` |
| Clickjacking / sniffing | `X-Frame-Options: DENY`, `frame-ancestors 'none'`, `nosniff` | middleware |
| Fuite par cache / referrer | `Cache-Control: no-store`, `Referrer-Policy: no-referrer` | middleware |
| Erreurs verbeuses | L'UI affiche des messages génériques (422 / 5xx) | `app.js` |
| Décision automatisée opaque | Règles déterministes, `rule_id` + `rule_version` + valeurs attendues/observées ; **aucun LLM** dans la décision | `services/rules` |
| Supply chain | Dépendances épinglées, peu nombreuses ; CI à chaque push | `requirements.txt`, CI |

## 2. Écarts connus avant mise en production
1. **Authentification / autorisation** absentes (OIDC + rôles : lecteur, valideur).
2. **Journal d'audit** serveur absent : les décisions Valider/Rejeter ne sont pas persistées (qui, quand, quoi, version de règle).
3. **TLS** à terminer au reverse proxy ; HSTS à activer.
4. **Limitation de débit** (par IP / jeton) et limite de taille du corps HTTP.
5. **Conteneur** : utilisateur non-root, image minimale, scan de vulnérabilités (pip-audit, Trivy), Dependabot.
6. **CSP de `/docs`** assouplie (assets CDN Swagger) : à désactiver en production.

## 3. Données et conformité
- **Données traitées** : identifiants de factures, fournisseurs, montants. Aucune donnée personnelle directe, mais un identifiant de fournisseur personne physique peut en être une : appliquer **RGPD** (minimisation, finalité, durée de conservation).
- **Pas de persistance** : le service ne stocke rien (traitement en mémoire). Les logs ne doivent pas contenir de montants.
- **Traçabilité** (attentes d'audit financier type contrôle interne) : versionner les règles, conserver le résultat d'analyse et la décision humaine avec horodatage.
- **Explicabilité** : chaque constat expose règle, version, attendu, observé et raison.
- **Intégrité numérique** : `Decimal` pour éviter les erreurs binaires ; tolérance documentée.

## 4. Modèle de menace (synthèse)
| Acteur | Scénario | Réponse |
|---|---|---|
| Utilisateur malveillant | Lot géant / JSON piégé | limites + validation |
| Fournisseur de données | Champ contenant `<script>` | rendu `textContent`, CSP |
| Initié | Valider un écart sans trace | audit serveur (à implémenter) |
| Attaquant externe | Appel direct sans identité | authN/authZ (à implémenter) |
