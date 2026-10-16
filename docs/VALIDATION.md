# État de validation

Validation effectuée le 16 octobre 2026.

## Résultats confirmés

- Suite automatisée : 28 tests réussis ; le test d’intégration Neo4j est séparé car il exige un serveur réel.
- Le MILP a été comparé à une énumération exhaustive indépendante sur six variantes, y compris des cas irréalisables.
- Les fenêtres horaires, escales, limites de vagues et de CO₂, compatibilités portuaires, consommations et unités sont vérifiées.
- La relaxation fournit une borne inférieure cohérente avec la solution entière.
- L’exercice de PL vérifie la faisabilité, la valeur du dernier tableau du simplexe et la dualité forte pour quatre niveaux de capacité.
- Le flot maximal égale la coupe minimale et respecte la conservation aux ports intermédiaires.
- Les huit cellules de code du notebook ont été exécutées ; leurs sorties sont enregistrées dans le fichier `.ipynb`.
- L’interface a été testée à 1512 × 982 et 390 × 844 pixels, sans débordement horizontal ni erreur dans la console du navigateur.
- Parcours navigateur validés : scénario équilibré, stratégie confort, cas météo impossible, sensibilité, simplexe, algorithmes de graphes, inspection du graphe et export JSON.

Commande de reproduction :

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -X utf8 scripts/verify_notebook.py
```

## Intégration Neo4j

Le connecteur, l’import idempotent, les requêtes Cypher et un test de parité entre Neo4j et le fichier local sont fournis. Le test réel n’a pas pu être achevé dans la session Codex actuelle : l’environnement Windows qui exécute les commandes bloque le mécanisme de boucle locale utilisé par le sélecteur Java/Netty avant même l’ouverture du serveur Neo4j. Cette limite concerne l’environnement d’exécution, pas une erreur remontée par les requêtes du projet.

La voie de validation prévue reste : Docker Compose, Neo4j Desktop ou une base Neo4j existante. Une fois la base disponible :

```powershell
$env:NEREIS_INTEGRATION = '1'
.\.venv\Scripts\python.exe -m pytest tests/test_neo4j_integration.py -q
```

Le tableau de bord expose explicitement la source active. En mode `neo4j`, une indisponibilité produit une réponse 503 ; aucun repli local silencieux n’est effectué.

## Ce que ces tests ne prouvent pas

Ils démontrent la cohérence du logiciel et de la formulation sur le jeu synthétique. Ils ne valident pas les performances physiques d’un navire réel, les capacités officielles des ports, les prévisions météo, la sécurité nautique, le confort clinique ou la conformité réglementaire complète.
