# Soutenance NEREIS — trame de 12 minutes

Cette trame est un guide oral et de démonstration. Adapter les noms des membres, la durée et le format à l’enseignant. Ce fichier n’est pas un diaporama PowerPoint.

## 0:00–1:00 · Le besoin

« Une route courte n’est pas nécessairement la meilleure route. Un paquebot doit aussi respecter des horaires, des capacités portuaires et une limite météo. Notre projet transforme ces contraintes en une décision explicable. »

Afficher la vue d’ensemble. Présenter le trajet Barcelone–La Goulette et préciser immédiatement que les données sont synthétiques.

## 1:00–2:30 · Le graphe

Ouvrir le graphe de connaissances. Sélectionner Aurora, puis un tronçon et une zone météo. Expliquer la différence entre nœuds, relations et propriétés.

Montrer une requête Cypher de filtrage des ports. Si Neo4j est actif, afficher le statut connecté et Neo4j Browser. Sinon dire explicitement que la démonstration utilise le même jeu local et que l’intégration réelle n’a pas été exécutée dans cette session.

## 2:30–5:00 · Le modèle

Ouvrir Laboratoire RO → Modèle maritime. Définir une variable binaire : « utiliser ce tronçon à 18 nœuds ». Expliquer conservation du flot, escales, durée et CO₂.

Souligner que les vagues dangereuses et les ports incompatibles éliminent une option. Ils ne peuvent pas être compensés par un coût plus faible.

Expliquer la discrétisation : la loi physique peut être non linéaire, mais ses évaluations deviennent des coefficients constants dans le MILP.

## 5:00–7:00 · La décision et ses compromis

Afficher les quatre stratégies. Comparer consommation et durée entre économie et horaire. Ouvrir une stratégie pour visualiser les vitesses des tronçons.

Dire : « Ces points sont non dominés parmi quatre stratégies évaluées ; nous n’affirmons pas avoir calculé tout le front de Pareto. »

Montrer l’analyse de sensibilité. Expliquer pourquoi un changement de vitesse discret produit des sauts plutôt qu’une courbe parfaitement lisse.

## 7:00–8:00 · Le cas impossible

Choisir météo « Forte dégradation », seuil de vagues « 0,5 m », puis calculer. Le système doit annoncer l’absence de route réalisable et retirer les anciens KPI.

Dire : « Reconnaître l’impossibilité fait partie de la décision. Le système ne relâche pas automatiquement les contraintes de sécurité. »

Revenir ensuite à « Épisode de mistral », seuil « 3,5 m », durée « 78 h », priorité « Équilibre », navire « Aurora », puis recalculer.

## 8:00–9:30 · Liens avec le cours

Ouvrir le PL graphique et avancer un pivot du simplexe. Montrer le dual et les prix marginaux. Distinguer cet exercice de la résolution du MILP maritime.

Afficher Dijkstra et le flot maximal. Expliquer que Ford–Fulkerson concerne ici la capacité d’un réseau, et non le choix d’un itinéraire individuel.

## 9:30–10:30 · La preuve

Présenter les tests. « Sur nos petites instances, une recherche exhaustive indépendante confirme l’objectif trouvé par le solveur. Nous vérifions également les fenêtres temporelles, la dualité et le théorème flot maximum–coupe minimale. »

Ne pas confondre preuve de correction numérique et validation des hypothèses physiques.

## 10:30–12:00 · Limites et perspectives

Présenter l’article VISIR-2 comme référence de démarche, en précisant que le choix doit être approuvé si une liste d’articles est imposée.

Terminer sur trois extensions : attente aux ports, météo variable dans le temps, puis données réelles validées. Éviter de promettre une conformité juridique ou une utilisation à bord.

## Questions probables du jury

**Pourquoi Neo4j plutôt qu’un simple fichier ?** Le graphe rend les liens entre route, météo, navire et règle interrogeables et contextualisés. Le fichier autonome sert à la reproductibilité et ne prouve pas un gain de performance de la base graphe.

**Pourquoi HiGHS plutôt qu’OR-Tools ou Gurobi ?** C’est un solveur libre adapté au MILP, accessible via SciPy et sans licence. Le besoin du sujet est la résolution effective du modèle ; les outils cités dans le sujet sont des exemples.

**La consommation est cubique : pourquoi parler de programmation linéaire ?** Les vitesses sont discrètes. On précalcule les consommations pour chacune, puis on choisit parmi des options avec des variables binaires.

**Pourquoi ne pas pondérer sécurité et satisfaction directement ?** La sécurité est traitée comme condition de faisabilité. La satisfaction réelle n’est pas observée : seul un indicateur d’exposition aux vagues est disponible.

**La solution est-elle optimale ?** Pour le problème discret défini et lorsque HiGHS retourne le statut optimal. Pas pour toutes les routes géographiques, toutes les vitesses continues ni toutes les incertitudes réelles.

**Le prix dual s’applique-t-il au programme entier ?** Non. Il concerne la relaxation locale. Les variantes entières sont réoptimisées pour mesurer leurs effets.

**Et si l’arrivée est avant l’ouverture du port ?** Dans cette version, cette option est irréalisable : l’attente n’est pas modélisée. Ajouter une variable d’attente et sa consommation serait une extension explicite.
