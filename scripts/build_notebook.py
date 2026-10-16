"""Create a portable educational notebook without embedding stale outputs."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
cells=[]
def md(text): cells.append(dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True)))
def code(text): cells.append(dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[]))
md('''# NEREIS — Recherche opérationnelle maritime

Notebook reproductible accompagnant le tableau de bord. Données **synthétiques**. Exécuter les cellules dans l’ordre avec l’environnement du projet.

Objectif : comprendre la formulation, comparer les stratégies, vérifier la relaxation et expérimenter sur le graphe. La sécurité demeure une contrainte.
''')
code('''from pathlib import Path
import sys
root = Path.cwd()
if root.name == 'notebooks': root = root.parent
sys.path.insert(0, str(root))
from app.repository import fixture, graph_view
from app.models import Scenario
from app.optimizer import solve, compare, sensitivity, graph_algorithms, enumerate_reference
from app.education import linear_lab
data = fixture()
print({key: len(data[key]) for key in ('ships', 'ports', 'legs', 'zones')})
''')
md(r'''## 1. Modèle discret

La variable $x_{e,k}$ choisit le tronçon $e$ à la vitesse $k$. Les coefficients sont calculés pour 14, 18 et 22 nœuds : la loi de propulsion cubique est évaluée **avant** l’optimisation.

$$\min \sum_{e,k} x_{e,k}\left(w_c C_{e,k}/180000+w_t T_{e,k}/80+w_q Q_{e,k}/150\right).$$

Les contraintes portent sur le flot, les escales, les horaires et le CO₂. Les ports incompatibles et tronçons dangereux sont retirés. Lire `docs/RAPPORT.md` pour les équations complètes.
''')
code('''scenario = Scenario()
result = solve(data, scenario)
print(result['status'], result['ports'])
result['totals']
''')
md('''## 2. Arbitrages multi-objectifs

Comparer les mêmes contraintes avec quatre jeux de poids. La non-dominance est évaluée uniquement parmi ces solutions, pas sur tout l’espace de Pareto.
''')
code('''strategies = compare(data, scenario)
for r in strategies:
    print(r['label'], r['ports'], round(r['totals']['fuel'], 2), round(r['totals']['duration'], 2), r['nondominated'])
''')
md('''## 3. Relaxation et sensibilité

La relaxation LP fournit une borne inférieure. Le prix dual est local à cette relaxation et ne mesure pas les changements discrets du MILP.
''')
code('''print(result['lp'])
for r in sensitivity(data, scenario):
    print(r['deadline'], r['status'], r['objective'])
''')
md('''## 4. Validation indépendante

Sur ce petit graphe, énumérer tous les chemins et toutes les vitesses est possible. Cet oracle permet de contrôler la formulation matricielle.
''')
code('''objective, route = enumerate_reference(data, scenario)
assert abs(objective - result['objective']) < 1e-7
print('Optimum MILP confirmé par énumération :', objective)
impossible = solve(data, Scenario(weather='storm', max_wave=0.5))
assert impossible['status'] == 'infeasible'
print('Scénario impossible correctement détecté.')
''')
md(r'''## 5. PL graphique, simplexe et dualité

Exercice distinct : maximiser $40x+30y$ sous $2x+y\leq100$, $x+2y\leq80$, $x,y\geq0$. Le tableau de bord affiche les pivots et le polygone réalisable.
''')
code('''lp = linear_lab(100)
print('Solution :', lp['solution'], 'objectif :', lp['objective'])
print('Prix duaux :', lp['dual'])
assert abs(100*lp['dual'][0] + 80*lp['dual'][1] - lp['objective']) < 1e-7
for step in lp['steps']:
    print(step['explanation'])
    print(step['tableau'])
''')
md('''## 6. Parcours, Dijkstra et flot maximum

Dijkstra ignore les contraintes du MILP autres que le préfiltrage. Le flot maximal est un exercice de capacité de corridors en créneaux/jour ; il ne choisit pas un itinéraire individuel.
''')
code('''algorithms = graph_algorithms(data, scenario)
print('BFS :', algorithms['bfs'])
print('DFS :', algorithms['dfs'])
print('Distance minimale :', algorithms['shortest'], algorithms['distance'])
print('Flot / coupe :', algorithms['max_flow'], algorithms['min_cut'])
assert algorithms['max_flow'] == algorithms['min_cut']
''')
md('''## 7. Expériences à discuter

1. Imposer Marseille et comparer à la solution initiale.
2. Réduire la durée maximale : quelles vitesses changent ?
3. Choisir Atlas : quels ports deviennent incompatibles ?
4. Réduire le plafond CO₂ jusqu’à l’infaisabilité.
5. Expliquer pourquoi carburant et CO₂ ne sont pas indépendants ici.

Les gains calculés décrivent ces hypothèses, pas une économie garantie en exploitation réelle.
''')
code('''variants = {
    'Marseille obligatoire': Scenario(required_port='MRS', deadline=100),
    'Horaire serré': Scenario(deadline=50),
    'Grand navire': Scenario(ship='ATLAS', deadline=100),
    'Plafond CO2 strict': Scenario(co2_limit=200),
}
for name, settings in variants.items():
    r = solve(data, settings)
    print(name, r['status'], r.get('ports'), r.get('totals', {}).get('fuel'))
''')
md('''## 8. Neo4j et sources

Lancer l’import avec `python -m app.seed_neo4j`, puis activer `NEREIS_DATA_SOURCE=neo4j`. Les identifiants sont fournis dans l’environnement, jamais dans le notebook. Les requêtes sont dans `neo4j/queries.cypher`.

Référence proposée : [VISIR-2, Mannarini et al. (2024)](https://doi.org/10.5194/gmd-17-4355-2024). La liste Scopus de l’enseignant reste à vérifier. Sources et limites : `docs/SOURCES.md`.
''')
nb=dict(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'}},nbformat=4,nbformat_minor=5)
for i,cell in enumerate(cells): cell['id']=f'nereis-{i:02d}'
(ROOT/'notebooks').mkdir(exist_ok=True)
(ROOT/'notebooks'/'NEREIS_RO.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=2),encoding='utf-8')
print('Notebook créé.')
