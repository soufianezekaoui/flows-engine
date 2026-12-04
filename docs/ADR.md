# Décisions d'architecture (ADR)

| # | Décision | Raison | Alternative écartée |
|---|---|---|---|
| 1 | Règles = fonctions pures dans `services/rules/` | testables, lisibles, extensibles | classe abstraite `Rule` (sur-ingénierie à 4 règles) |
| 2 | `Decimal(str(x))` | précision financière, tolérance fiable | `float` + `round` |
| 3 | `NOT_CHECKED` quand un champ manque | un contrôle impossible n'est jamais conforme | traiter `None` comme 0 |
| 4 | TVA et TTC en deux règles | granularité d'audit, indépendance | une règle unique |
| 5 | Sortie `Finding` typée, dicts JSON à la frontière | contrat OpenAPI stable, tests existants préservés | ajout d'un champ `summary` (casserait `{"analyzed_count":0,"findings":[]}`) |
| 6 | Synthèse calculée côté UI | contrat API inchangé | endpoint `/summary` |
| 7 | Front statique sans framework ni CDN | CSP stricte, zéro dépendance, déploiement simple | React/Vite (build + dépendances) |
| 8 | Mermaid pour l'UML | diff Git lisible, rendu GitHub | exports image non versionnables |
| 9 | Avoir nul → `REVIEW` | ni négatif ni clairement erroné | `PASS` |
