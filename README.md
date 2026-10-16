# NEREIS · Maritime Decision Lab

**Projet universitaire de recherche opérationnelle : aide à la décision pour une croisière en Méditerranée.**

Une application complète en français, un modèle MILP réellement résolu, un connecteur Neo4j et un laboratoire pédagogique. Les données sont synthétiques et clairement identifiées. Le projet ne constitue pas un système de navigation maritime opérationnel.

![Aperçu de NEREIS](docs/dashboard.png)

## Démarrer sur ce PC

Double-cliquer sur **`Lancer-NEREIS.cmd`**, puis ouvrir **http://127.0.0.1:8765**. Garder la fenêtre de lancement ouverte. L’environnement Python local est déjà préparé.

Si le serveur est déjà en fonctionnement, ouvrir simplement l’adresse. Pour utiliser un autre port :

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1 -Port 8766
```

Sur une autre machine, installer Python 3.12 ou plus récent, puis :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

Sur macOS/Linux, remplacer `.venv\Scripts\python.exe` par `.venv/bin/python`. Les polices web sont facultatives : une police système est utilisée en leur absence. La carte et les calculs sont locaux, sans clé API ni fournisseur météo requis.

## Ce qui est inclus

- **Vue d’ensemble** : carte, navire, itinéraire, consommation, durée, CO₂, confort et alertes.
- **Scénarios** : quatre stratégies, non-dominance parmi les solutions calculées, sensibilité à la durée, historique local.
- **Graphe** : 30 nœuds métier, 69 relations, inspection des propriétés et requêtes Cypher.
- **Laboratoire RO** : formulation MILP, relaxation et prix dual, exercice graphique de PL, tableaux du simplexe, BFS, DFS, Dijkstra, Edmonds–Karp et coupe minimale.
- **Dossier scientifique** : périmètre, hypothèses, calendrier sur quatre semaines et article proposé.
- **Exports** : scénario JSON, traversée CSV et impression PDF via le navigateur.
- **API documentée** : http://127.0.0.1:8765/docs.

Les boutons lancent de vrais calculs. Les poids, la météo, le navire et les contraintes affectent la solution. Aucune donnée météo en direct n’est présentée comme réelle.

## Architecture

```text
web/                      Interface HTML/CSS/JavaScript, sans framework lourd
app/main.py               API FastAPI et serveur de l’interface
app/optimizer.py          MILP HiGHS, relaxation, sensibilité, graphes
app/education.py          PL pédagogique et tableaux du simplexe
app/repository.py         Extraction JSON ou Neo4j, sans repli silencieux
app/seed_neo4j.py          Import paramétré et idempotent du graphe
data/mediterranean.json    Jeu de données synthétique versionné
neo4j/queries.cypher       Requêtes de démonstration
notebooks/                Notebook d’expérimentation
docs/                     Rapport, soutenance, résultats et validation
tests/                    Tests scientifiques, API et intégration optionnelle
```

La formulation appartient à la programmation linéaire en nombres entiers : les coefficients de temps et de carburant sont précalculés pour trois vitesses. Le solveur est **HiGHS**, via SciPy, sans licence commerciale. **NetworkX** fournit les algorithmes de graphes. L’interface personnalisée remplit le rôle d’un tableau de bord Streamlit/Dash avec une présentation plus libre.

## Activer Neo4j

Le mode autonome lit le fichier JSON. Le mode Neo4j lit réellement les propriétés et relations de la base avant chaque résolution ; une panne de base produit une erreur explicite, jamais des résultats locaux présentés comme connectés.

### Option A — Tout lancer avec Docker Compose

1. Démarrer Docker Desktop et attendre que le moteur Linux soit disponible.
2. Copier `.env.example` vers `.env`, remplacer `NEO4J_PASSWORD` par un mot de passe local choisi.
3. Arrêter le serveur local s’il utilise déjà le port 8765.
4. Exécuter :

```powershell
docker compose up --build -d
```

La base démarre, le service `seed` importe le graphe, puis l’application s’ouvre en mode Neo4j. Dashboard : http://127.0.0.1:8765 ; Neo4j Browser : http://127.0.0.1:7474. Utilisateur : `neo4j`. Le volume conserve les données. `docker compose down` arrête les services sans supprimer le volume.

### Option B — Base Neo4j existante, serveur Python local

Utiliser une base de démonstration dédiée. L’import utilise le label `Nereis` et ne supprime pas les données existantes. Il actualise ses propres entités lors d’une réimportation.

```powershell
$env:NEO4J_URI = 'bolt://localhost:7687'
$env:NEO4J_USER = 'neo4j'
$env:NEO4J_PASSWORD = 'votre-mot-de-passe-local'
.\.venv\Scripts\python.exe -m app.seed_neo4j
.\start.ps1 -Neo4j
```

Les secrets restent côté serveur. `.env` est ignoré par Git. Le serveur Python local **ne charge pas automatiquement** `.env` : cette option utilise les variables PowerShell ci-dessus. Docker Compose charge `.env` lui-même.

## Vérifier le projet

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe scripts/benchmark.py
```

Les tests comparent notamment le solveur à une énumération exhaustive indépendante, vérifient les contraintes, les situations impossibles, la dualité forte de l’exercice PL et l’égalité flot/coupe.

Le test Neo4j réel est volontairement séparé :

```powershell
$env:NEREIS_INTEGRATION = '1'
.\.venv\Scripts\python.exe -m pytest tests/test_neo4j_integration.py -q
```

Il nécessite une base dédiée accessible et les identifiants ci-dessus. Il importe les données deux fois pour vérifier l’idempotence et compare la solution obtenue à celle du mode autonome.

## Livrables universitaires

- [Rapport technique et mathématique](docs/RAPPORT.md)
- [Trame de soutenance et démonstration](docs/SOUTENANCE.md)
- [État de validation et limites](docs/VALIDATION.md)
- [Sources et provenance](docs/SOURCES.md)
- [Notebook reproductible](notebooks/NEREIS_RO.ipynb)
- [Résultats calculés](docs/benchmark.json)

## Limites à présenter honnêtement

Ce sont des cas **géographiquement plausibles mais non calibrés sur des données d’exploitation**. Les ports ne sont pas certifiés compatibles et le confort n’est pas un modèle de tenue à la mer. La réglementation est réduite au seuil de soufre méditerranéen, sans certification complète. Les scénarios météo ne sont pas des prévisions.

L’article VISIR-2 est une proposition cohérente, pas un choix confirmé dans la liste Scopus de l’enseignant. Cette liste n’a pas été fournie.

L’application complète exige Python et, pour le mode connecté, Neo4j. Elle est livrée et testée localement ; elle n’est pas publiée sur un hébergement statique, qui ne pourrait pas exécuter le solveur Python ni la connexion Bolt à Neo4j.
