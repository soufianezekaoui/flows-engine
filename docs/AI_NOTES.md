# Note sur l'utilisation de l'intelligence artificielle

Cette note présente la manière dont j'ai utilisé un assistant
d'intelligence artificielle (IA) dans le cadre du mini-projet FLOWS.
Elle précise les tâches auxquelles l'IA a contribué, les décisions qui
relèvent de mon travail et les sources des règles et des choix de
conception.

L'objectif est d'assurer une démarche transparente et vérifiable : je
dois être en mesure d'expliquer et de défendre les choix techniques
ainsi que le fonctionnement du projet.

## 1. Principe de travail

J'ai utilisé l'IA comme un **assistant d'ingénierie** pour accélérer
certaines tâches de développement, rechercher des pratiques adaptées,
structurer le code et préparer des tests. Elle ne définit pas le besoin
métier et ne remplace ni mon analyse ni ma validation.

Les exigences proviennent de l'énoncé FLOWS. Je les analyse, les
transforme en consignes techniques précises, puis j'examine les
propositions de l'IA, les adapte si nécessaire et vérifie leur
comportement par la lecture du code et l'exécution de tests.

---

Source de décision Responsabilités

---

**Énoncé FLOWS (document Word)** Définition des règles métier, des
contraintes, du jeu de données, du
format attendu des constats et des
livrables.

**Moi** Analyse du besoin, définition du
périmètre, formulation des
hypothèses, arbitrages techniques,
acceptation ou rejet des
propositions et validation du
résultat.

**Assistant IA** Aide à la production de code, à la
structuration, à la génération de
tests, à la documentation et à la
recherche de bonnes pratiques.

---

## 2. Contributions de l'IA au projet

L'assistant IA m'a notamment aidé dans les domaines suivants :

1.  **Développement et amélioration du code applicatif** :
    implémentation de modules de règles sous forme de fonctions pures,
    utilisation de `Decimal` pour les calculs monétaires et détection
    des doublons par regroupement des factures dans un dictionnaire
    indexé par une clé métier. Cette approche présente une complexité
    moyenne en O(n), au lieu d'une comparaison exhaustive deux à deux en
    O(n²).

2.  **Application des bonnes pratiques FastAPI** : séparation des
    responsabilités entre `api`, `schemas` et `services`, validation
    Pydantic aux frontières de l'application, utilisation de
    `response_model`, ajout d'en-têtes de sécurité et mise à disposition
    des fichiers statiques par l'application.

3.  **Structuration de l'architecture** : proposition d'une architecture
    modulaire, extensible et maintenable. Chaque règle est isolée dans
    son propre module et intégrée à l'orchestrateur. Le contrat de
    sortie est versionné au moyen des champs `rule_id` et
    `rule_version`. La couche de présentation reste découplée de la
    logique métier.

4.  **Préparation des tests** : aide à la rédaction de tests unitaires
    par règle, de tests paramétrés (notamment pour les matrices de
    signes et les bornes de tolérance), d'un test d'intégration sur
    `data/invoices.json` et de tests d'API (réponse 422, taille maximale
    des lots et présence des en-têtes de sécurité).

5.  **Documentation technique** : aide à la rédaction de diagrammes UML
    avec Mermaid, d'une note de sécurité et de conformité, de décisions
    d'architecture (ADR) et d'un guide Git.

Ces contributions constituent une aide à la réalisation. Le code et les
décisions proposés ont été relus et vérifiés avant leur intégration.

## 3. Exemples de prompts utilisés

Les prompts précisent généralement le rôle attendu, le contexte du
projet, les contraintes, le format de sortie et les critères de
vérification. Voici quelques exemples représentatifs.

### 3.1. Implémentation d'une règle métier

```text
Rôle : développeur backend senior Python 3.11 / FastAPI, spécialiste des données financières.

Contexte : service d’analyse de factures multi-ERP. Contrainte du document FLOWS :
un contrôle impossible ne doit jamais être déclaré conforme.

Tâche : écris la règle VAT_AMOUNT (vat_amount = amount_ht × vat_rate / 100)
dans app/services/rules/vat.py.

Contraintes :
- fonction pure, sans effet de bord ;
- utiliser Decimal (pas float) ;
- tolérance absolue de 0,02 incluse ;
- champ manquant => NOT_CHECKED avec la liste des champs manquants ;
- vat_rate = 0 est une valeur valide ;
- ne pas arrondir le montant attendu.

Format : code Python typé et docstring expliquant les choix.

Vérification : liste les cas limites traités et ceux qui restent ambigus.
```

### 3.2. Revue d'architecture

```text
Rôle : architecte logiciel.

Contexte : voici l’arborescence de mon projet FastAPI (api / schemas / services).

Tâche : critique-la selon les principes SOLID, la testabilité et l’extensibilité.
Propose au maximum cinq améliorations, classées selon leur rapport bénéfice/coût,
sans sur-ingénierie pour un mini-projet de trois heures.

Pour chaque proposition, indique :
- le problème ;
- la solution ;
- le compromis ;
- ce que je perds si je ne l’applique pas.
```

### 3.3. Génération de tests ciblés

```text
Rôle : ingénieur QA.

Tâche : écris des tests pytest pour la fonction check() de
app/services/rules/document_type.py.

Contraintes :
- utiliser @pytest.mark.parametrize ;
- couvrir INVOICE et CREDIT_NOTE avec montant négatif, nul et positif ;
- couvrir les types en minuscules ou avec des espaces ;
- couvrir un type inconnu ;
- couvrir amount_ht manquant ;
- prévoir des noms de tests explicites ;
- éviter toute dépendance au jeu de données réel.

Format : un fichier tests/test_document_type.py,
sans modifier les tests existants.
```

### 3.4. Génération de tests d'intégration et d'API

```text
Contexte : le fichier data/invoices.json contient 14 factures avec des cas particuliers
(FAC-001 en quatre exemplaires, dont un seul vrai doublon inter-ERP,
un écart de 0,01 toléré, une devise manquante, etc.).

Tâche :
- écris un test d’intégration qui vérifie le statut attendu de chaque cas ;
- ajoute des tests d’API couvrant un payload invalide (422),
  un lot de plus de 5 000 factures (422) et la présence des en-têtes de sécurité.

Contrainte : les tests existants ne doivent pas être affaiblis.
```

### 3.5. Recherche de bonnes pratiques

```text
Quelles sont les bonnes pratiques de sécurité pour une API FastAPI
qui sert également un front-end statique ?

Réponds sous forme de tableau avec :
- le risque (et la référence OWASP pertinente, si applicable) ;
- la mesure concrète ;
- l’emplacement correspondant dans le code ;
- les travaux restant à effectuer avant une mise en production.

Distingue les mesures réalisables dans un exercice de trois heures
de celles qui relèvent d’un environnement de production.
```

### 3.6. Revue critique de mon code

```text
Voici mon implémentation de la détection des doublons.

Joue le rôle d’un relecteur exigeant :
- recherche les cas limites non couverts (casse, espaces, même ERP répété,
  groupes mixtes) ;
- identifie les risques de faux positifs ;
- propose un test qui échoue pour chaque défaut identifié.

Ne modifie pas le code avant d’avoir expliqué les problèmes et les tests proposés.
```

## 4. Origine des règles, contraintes et choix de conception

Les règles métier et les choix techniques ne proviennent pas tous de la
même source. Il est important de distinguer les exigences imposées par
FLOWS des décisions d'implémentation prises pour y répondre.

---

Élément Source ou justification

---

Règles B à E, tolérance de 0,02, **Document Word fourni par FLOWS**, utilisé comme source de
statuts, champs des constats et vérité pour les exigences du projet.
livrables

Jeu de données `invoices.json` et **Fichier fourni par FLOWS**.
cas particuliers

Bonnes pratiques FastAPI, Pydantic Documentation officielle de
et organisation en couches [FastAPI](https://fastapi.tiangolo.com/) et de
[Pydantic](https://docs.pydantic.dev/), complétée par des
retours d'expérience techniques.

Précision des calculs monétaires Documentation officielle du module
avec `Decimal` [`decimal`](https://docs.python.org/3/library/decimal.html)
et nécessité de maîtriser la précision des calculs
financiers.

Sécurité : CSP, en-têtes HTTP, Recommandations de l'[OWASP](https://owasp.org/) et
validation et prévention des XSS documentation [MDN Web Docs](https://developer.mozilla.org/).

Palette graphique et ergonomie du Brief graphique fourni et principes usuels de conception des
tableau de bord interfaces de suivi financier.

UML, ADR et modèle C4 Pratiques et ressources de documentation d'architecture,
notamment [Mermaid](https://mermaid.js.org/) et le [modèle
C4](https://c4model.com/).

Messages de commit, Git et CI Convention [Conventional
Commits](https://www.conventionalcommits.org/) et pratiques
courantes de développement collaboratif avec Git.

---

Les règles métier ne sont donc pas inventées par l'IA : elles sont
tirées de l'énoncé et des données fournis par FLOWS. Les références
publiques servent à éclairer les choix techniques. L'IA m'aide à
appliquer, structurer et tester ces éléments, mais les décisions finales
restent sous ma responsabilité.

## 5. Vérification et responsabilité

Je ne considère pas le code généré par l'IA comme correct par défaut.
Chaque contribution doit être examinée et vérifiée avant d'être
conservée.

Les vérifications réalisées comprennent notamment :

- la relecture du code, règle par règle, et la vérification de sa
  cohérence avec l'énoncé ;
- l'exécution de la suite de tests `pytest` (40 tests dans la version
  vérifiée) ;
- le contrôle des 14 factures du jeu de données au moyen d'un test
  d'intégration ;
- l'ouverture de l'application dans un navigateur pour vérifier le
  rendu et l'absence d'erreurs dans la console.

### Exemples de corrections apportées après génération

- **Formatage du résultat de `VAT_AMOUNT`** : un test a révélé que
  `Decimal("1000.0") × 20 / 100` était affiché sous la forme `200.000`
  au lieu de `200`. J'ai corrigé la fonction `fmt()` en normalisant le
  `Decimal` avant l'affichage. Le test initial a été conservé.

- **Présentation des doublons dans l'interface** : deux lignes
  affichaient la même liste d'ERP, ce qui rendait leur interprétation
  ambiguë. L'affichage a été clarifié avec la distinction « ERP de la
  ligne (aussi : autres ERP) ».

- **Préservation du contrat de l'API** : une première proposition
  consistait à ajouter un champ `summary` à la réponse. Cela aurait
  modifié le contrat attendu, notamment pour une réponse telle que
  `{"analyzed_count": 0, "findings": []}`. J'ai retenu une autre
  approche : la synthèse est calculée côté interface, conformément aux
  décisions documentées dans les ADR 5 et 6.

Ces exemples illustrent le fait que les propositions de l'IA ne sont pas
intégrées automatiquement : elles peuvent être corrigées, adaptées ou
rejetées lorsqu'elles ne respectent pas les exigences ou les contraintes
du projet.

## 6. Limites et points de vigilance

L'utilisation de l'IA comporte plusieurs limites :

- **Risque d'erreur** : l'IA peut produire du code vraisemblable mais
  incorrect, incomplet ou inadapté au contexte. La relecture et
  l'exécution des tests restent indispensables.
- **Hypothèses de conception** : certaines décisions sont des
  hypothèses que j'ai dû prendre et documenter dans le README. C'est
  notamment le cas du traitement d'un montant nul en `REVIEW`, d'un
  type inconnu en `NOT_CHECKED` et de l'absence d'arrondi du montant
  attendu. Ces hypothèses peuvent être discutées et doivent être
  justifiées au regard du périmètre du projet.
- **Limites du périmètre** : les mesures de sécurité et les
  fonctionnalités réalisées répondent au cadre du mini-projet ; elles
  ne signifient pas que l'application est prête pour une mise en
  production.
- **Indépendance de l'analyse métier** : aucun modèle de langage
  n'intervient au moment de l'exécution des contrôles. Les décisions
  de contrôle sont déterministes et reproductibles à partir des
  données et des règles implémentées.

## 7. Points que je suis en mesure d'expliquer à l'oral

Je dois pouvoir justifier les principaux choix et comportements du
projet, notamment :

- pourquoi utiliser `Decimal` plutôt que `float` pour les calculs
  monétaires ;
- pourquoi `NOT_CHECKED` ne peut jamais être assimilé à `PASS` ;
- pourquoi la clé de détection des doublons repose sur trois champs ;
- quelle est la différence entre un doublon inter-ERP et un doublon
  intra-ERP ;
- pourquoi la tolérance est inclusive ;
- pourquoi les contrôles de TVA et de TTC sont deux règles distinctes
  ;
- quelles sont les limites actuelles du projet, notamment
  l'authentification, le journal d'audit et la conversion des devises.

## Conclusion

L'intelligence artificielle a été utilisée comme un outil d'assistance
au développement, et non comme une source d'autorité sur le besoin
métier. Elle a contribué à accélérer l'implémentation, la structuration,
la documentation et les tests.

La compréhension des exigences, les hypothèses, les arbitrages de
conception, la vérification des résultats et la responsabilité du
livrable restent de mon ressort. Je dois ainsi être capable d'expliquer
le fonctionnement du projet et de justifier les décisions techniques qui
ont conduit à sa réalisation.
