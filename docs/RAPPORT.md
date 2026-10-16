# NEREIS — Tableau de bord d’aide à la décision maritime

**Recherche opérationnelle · Projet universitaire · Version 1.0 · 16 octobre 2026**

## 1. Problématique et contribution

Le projet étudie le choix d’un itinéraire de croisière et des vitesses de navigation en Méditerranée. La décision cherche un compromis entre coût du carburant, durée et exposition des passagers aux vagues, sous contraintes de sécurité, de compatibilité portuaire, d’horaires et d’émissions.

La contribution est une chaîne explicite reliant des connaissances contextualisées à un programme d’optimisation : les entités maritimes sont représentées dans Neo4j ; les propriétés et relations utiles sont extraites ; des coefficients de performance sont construits ; un MILP est résolu ; ses résultats et hypothèses sont rendus accessibles dans le tableau de bord.

Le démonstrateur répond au périmètre d’un mois. Il privilégie une expérience cohérente et vérifiable plutôt qu’une intégration exhaustive de tous les domaines de la navigation.

## 2. Périmètre du cas d’étude

Le départ est Barcelone, l’arrivée La Goulette. Six ports intermédiaires sont proposés : Marseille, Ajaccio, Cagliari, Civitavecchia, Naples et Palerme. Le réseau contient treize corridors orientés sans cycle. Il ne représente pas toutes les routes possibles en Méditerranée.

Deux navires fictifs, Aurora et Atlas, possèdent des caractéristiques différentes. Le choix d’Atlas exclut notamment des ports dont les hypothèses de gabarit sont insuffisantes. Les trois vitesses admissibles sont 14, 18 et 22 nœuds, sous réserve de la vitesse maximale du navire.

Les escales durent six heures. Le modèle n’autorise pas l’attente avant l’ouverture d’un port : il doit trouver une arrivée dans la fenêtre. Cette simplification est un choix explicite ; une extension pourrait ajouter une variable d’attente et son coût hôtelier.

Le départ de référence est fixé au 20 octobre 2026 à 06:00 UTC. Les fenêtres sont exprimées en heures après ce départ. Les heures affichées sont toutes en UTC.

## 3. Données et provenance

Les coordonnées identifient approximativement des lieux réels. Les distances des corridors, profondeurs, longueurs admissibles, créneaux horaires, capacités de flux, consommations et caractéristiques navales sont **des hypothèses synthétiques**, pas des données certifiées.

Les cinq zones météo portent une hauteur de vague et un vent de base. Trois régimes — calme, mistral et forte dégradation — appliquent des multiplicateurs documentés dans le fichier JSON. Les vagues affectent le temps, le carburant, l’inconfort et l’admissibilité. Le vent est affiché à titre descriptif, sans effet additionnel dans la fonction de performance.

Le fond géographique provient de Natural Earth, au 1:110 millions. Les corridors sont des polylignes schématiques, non des routes nautiques validées. Ils ne sont pas utilisables pour le pilotage.

Le seuil de soufre retenu pour l’ECA méditerranéenne est 0,10 % en masse, applicable depuis le 1er mai 2025, d’après l’OMI. Le prototype n’examine ni les équivalences techniques ni les autres règles MARPOL et locales. Il produit un **contrôle partiel**, pas une attestation de conformité.

## 4. Graphe de connaissances

Les six labels principaux sont `Ship`, `Port`, `WeatherZone`, `Regulation`, `Route` et `Leg`. Le label transversal `Nereis` isole les trente entités métier du projet. Un nœud de métadonnées stocke la version du jeu de données et les régimes météo.

Chaque `Leg` pointe vers un port de départ par `DEPARTS_FROM`, un port d’arrivée par `ARRIVES_AT`, une zone météo par `CROSSES` et la règle ECA par `SUBJECT_TO`. La route agrège les tronçons par `HAS_LEG`. La réglementation s’applique aux navires par `APPLIES_TO`. `CAN_SAIL` relie les navires au réseau candidat et ne signifie pas que toutes ses branches sont techniquement admissibles.

La distinction `Route` / `Leg` permet d’associer une information locale au bon tronçon, au lieu de la répéter au niveau du voyage complet. Les requêtes paramétrées filtrent les ports par tirant d’eau et longueur et extraient les zones et règles associées.

En mode Neo4j, les valeurs techniques, portuaires, réglementaires et météo de base sont lues dans les nœuds ; les extrémités et zones des tronçons sont obtenues par leurs relations. Les régimes synthétiques restent dans les métadonnées du jeu. Aucune erreur de connexion ne déclenche un repli silencieux sur le JSON.

## 5. Prétraitement et modèles de performance

Soit `d_e` la distance en milles nautiques, `v_k` la vitesse en nœuds et `H_e` la hauteur significative de vague synthétique.

La vitesse sur le fond est approximée par :

`v_eff(e,k) = v_k × max(0,65 ; 1 − 0,035 H_e)`

Le temps en mer vaut `t_e,k = d_e / v_eff(e,k)`. Un nœud étant un mille nautique par heure, le résultat est en heures. On définit `δ_i = 6 h` à un port intermédiaire et `δ_BCN = 0`, puis `T_e,k = t_e,k + δ_i`.

La consommation d’un tronçon est :

`F_e,k = t_e,k × q_ref × (v_k / v_ref)^3 × (1 + 0,08 H_e) + T_e,k × q_hôtel`

`q_ref` désigne une consommation de propulsion de référence en tonnes par heure. La charge hôtelière est ajoutée pendant la mer et le séjour au port de départ du tronçon. L’arrivée finale ne comporte pas de séjour facturé.

Le coût est `C_e,k = prix_carburant × F_e,k`. Les émissions de combustion sont `E_e,k = 3,206 × F_e,k`, avec 3,206 tCO₂/t comme hypothèse pour un combustible de type distillat. Il ne s’agit pas d’un bilan de cycle de vie.

L’exposition inconfortable est représentée par :

`Q_e,k = t_e,k × (H_e / 2)^2 × (v_k / 18)^2`

L’indice affiché est `100 / (1 + ΣQ / Σt_mer)`. Il n’est pas une probabilité de mal de mer et n’a pas été validé expérimentalement.

Un tronçon est retiré si sa hauteur de vague dépasse le seuil choisi, si l’un des ports est incompatible ou si le combustible dépasse le seuil ECA modélisé. Un port est compatible si sa profondeur supposée est au moins égale au tirant d’eau plus 1 m et si sa longueur admissible couvre celle du navire. Marées, squat, largeur et manœuvrabilité ne sont pas modélisés.

## 6. Formulation MILP

### Ensembles et variables

- `P` : ports ; `s = BCN`, `t = TUN`.
- `A` : couples admissibles `(e,k)` après prétraitement.
- `x_e,k ∈ {0,1}` : choix du tronçon et de la vitesse.
- `a_p ∈ [0,120]` : heure d’arrivée au port, relative au départ.
- `y_p = Σ_(e,k arrivant en p) x_e,k` : visite d’un port, une expression et non une variable supplémentaire.

### Fonction objectif

On minimise :

`Σ_(e,k) x_e,k [w_c C_e,k / 180000 + w_t T_e,k / 80 + w_q Q_e,k / 150]`.

Les poids sont positifs ou nuls et renormalisés pour sommer à un. Les échelles fixes sont des conventions pédagogiques de comparabilité, pas des normes. Un changement d’échelle modifie les compromis et doit donc être annoncé.

Le coût et le CO₂ sont parfaitement proportionnels à combustible et prix constants. Les traiter comme deux objectifs indépendants serait redondant : le CO₂ est ici une contrainte. La sécurité est également une contrainte non négociable dans une résolution donnée.

### Contraintes de chemin

Pour tout port, somme des sorties moins somme des entrées égale 1 au départ, −1 à l’arrivée et 0 ailleurs. La somme des entrées est au plus 1. Le graphe acyclique empêche les sous-tours ; les mêmes contraintes ne suffiraient pas pour un réseau cyclique général.

Le nombre minimal d’escales est imposé par la somme des entrées dans les ports autres que l’arrivée. Une escale obligatoire impose `y_p = 1`.

### Temps et fenêtres

`a_s = 0`. Pour chaque option `(e=(i,j),k)`, on pose `M_e,k = 120 + T_e,k` et :

`a_j − a_i ≥ T_e,k − M_e,k(1 − x_e,k)`

`a_j − a_i ≤ T_e,k + M_e,k(1 − x_e,k)`.

Si l’option est choisie, l’égalité temporelle est exacte. Sinon les bornes sont suffisamment larges pour ne pas imposer de relation artificielle entre les arrivées bornées.

Les fenêtres sont `ouverture_p × y_p ≤ a_p ≤ fermeture_p × y_p`. Un port non visité reçoit ainsi une arrivée nulle. Enfin `Σ T_e,k x_e,k ≤ D_max`.

### Émissions

`Σ E_e,k x_e,k ≤ E_max`.

### Pourquoi le modèle est linéaire

La loi cubique intervient dans le **calcul préalable des coefficients**, pour trois valeurs de vitesse connues. Les variables de décision n’apparaissent ensuite que linéairement. HiGHS résout donc un MILP, pas le problème physique continu original. L’optimalité concerne seulement ce réseau, ces vitesses et ces hypothèses.

## 7. Résolution et analyse multi-objectif

SciPy transmet le MILP à HiGHS. Une limite de temps et une tolérance d’écart sont définies. La sortie distingue une solution optimale d’une solution simplement réalisable et d’une absence de solution exploitable.

Quatre jeux de poids illustrent les arbitrages : équilibre `(0,50 ; 0,30 ; 0,20)`, économie `(0,90 ; 0,05 ; 0,05)`, horaire `(0,05 ; 0,90 ; 0,05)`, confort `(0,10 ; 0,10 ; 0,80)`. Toutes les autres contraintes sont inchangées.

La non-dominance est calculée sur coût, durée et inconfort parmi ces quatre résultats. Le nuage durée/carburant est une projection de cette comparaison. Les quatre points ne constituent pas le front de Pareto complet. Une somme pondérée peut manquer des solutions non supportées d’un problème entier ; une extension pertinente serait la méthode ε-contrainte.

## 8. Relaxation, dualité et sensibilité

La relaxation remplace l’intégralité par `0 ≤ x_e,k ≤ 1`. Le simplexe dual HiGHS fournit une borne inférieure de l’objectif de minimisation. Le tableau de bord montre cette borne, le nombre de variables fractionnaires et l’écart relatif à la solution entière.

Le multiplicateur de la contrainte de durée est indiqué dans les unités de l’objectif normalisé par heure. Il s’interprète localement pour la relaxation et peut dépendre d’une dégénérescence. Il ne représente pas la valeur d’une heure supplémentaire dans le MILP. La vraie sensibilité du modèle entier est évaluée par cinq résolutions avec des limites horaires différentes.

Un exercice distinct présente `max 40x + 30y`, sous `2x + y ≤ R`, `x + 2y ≤ 80`, `x,y ≥ 0`. Le domaine réalisable et chaque pivot du simplexe sont visibles. Le dual est `min Ru + 80v`, avec `2u + v ≥ 40`, `u + 2v ≥ 30`, `u,v ≥ 0`. Pour `R=100`, l’optimum vaut 2200, en `(40,20)`, et les prix duaux valent `(50/3,20/3)`.

## 9. Graphes et algorithmes du cours

BFS et DFS décrivent les ports atteignables depuis Barcelone dans le réseau techniquement et météorologiquement admissible. Leur ordre dépend de l’ordre des voisins ; ce n’est pas une décision économique.

Dijkstra calcule le plus court chemin en distance. Il sert de comparaison conceptuelle, mais ignore les fenêtres, les escales imposées et le plafond CO₂. Il ne faut donc pas le présenter comme une référence opérationnelle équivalente au MILP.

Le flot maximal représente un autre problème : l’acheminement de créneaux fictifs par jour à travers le réseau. Edmonds–Karp est une variante de Ford–Fulkerson fondée sur BFS. La capacité de la coupe minimale est calculée et confrontée au flot maximum. Les capacités sont portées par les arcs ; les champs de capacité des ports sont descriptifs, sans limitation supplémentaire dans cet exercice.

## 10. Validation

La stratégie de validation sépare correction de calcul et validité empirique. Des tests confrontent HiGHS à l’énumération exhaustive de tous les chemins simples et combinaisons de vitesses sur de petites instances. Cet oracle n’utilise pas les contraintes matricielles du MILP.

Les tests couvrent également les fenêtres, la somme des durées, les escales, la consommation hôtelière, l’exclusion météorologique, les ports incompatibles, les contraintes de CO₂, le soufre, la borne LP, la dualité forte et la conservation des flots.

L’interface est vérifiée dans un navigateur à 1512 pixels et à 390 pixels, y compris un scénario impossible, la sélection d’une stratégie, les tableaux du simplexe et l’inspection du graphe. Le fichier `VALIDATION.md` décrit précisément les vérifications réalisées et celles qui restent dépendantes d’un service externe.

Cette validation ne démontre pas que les consommations ou le confort correspondent à un navire réel. Une validation maritime nécessiterait des courbes constructeur, données météo historiques, routes nautiques et contraintes portuaires officielles.

## 11. Article scientifique proposé

Mannarini et al. (2024), *VISIR-2: ship weather routing in Python*, propose un modèle de routage utilisant des données environnementales et la recherche dans un graphe. L’article met en avant une implémentation accessible et une validation méthodique.

Il sert ici à discuter la reproductibilité et la différence entre un coût d’arc physique et un coefficient pédagogique. NEREIS ajoute une structure de connaissances, mais ne reproduit ni sa modélisation hydrodynamique ni ses expériences. Aucun gain publié n’est attribué à notre prototype. Le choix de l’article reste à confirmer avec la liste Scopus de l’enseignant.

## 12. Organisation sur un mois

La première semaine porte sur le cadrage, le dictionnaire des données, les sources et le schéma du graphe. La deuxième couvre la formulation et les expériences sur le solveur. La troisième relie le tableau de bord au calcul et à Neo4j. La quatrième est consacrée aux tests, à l’analyse des limites et à la soutenance.

Les extensions prioritaires sont l’ajout d’attente aux ports, une météo indexée par le temps et des contraintes d’arrivée robustes à plusieurs scénarios. Les extensions plus ambitieuses — routage géospatial libre, modèle de tenue à la mer, réglementation complète — demanderaient un projet supplémentaire.

## Références

- [Notebooks for Operations Research](https://or.engineeringcodehub.com/en/latest/).
- [Cours de recherche opérationnelle, École des Ponts](https://educnet.enpc.fr/file.php/297/CoursROPonts.pdf).
- [Document RO fourni avec le cours, URL corrigée](https://pagesperso.g-scop.grenoble-inp.fr/~braunern/RO.pdf).
- [OMI : entrée en vigueur de la Med SOx ECA](https://www.imo.org/en/MediaCentre/Pages/WhatsNew-2254.aspx).
- [Mannarini et al., VISIR-2, DOI 10.5194/gmd-17-4355-2024](https://doi.org/10.5194/gmd-17-4355-2024).
- [SciPy — milp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html).
- [Neo4j — Python Driver Manual](https://neo4j.com/docs/python-manual/current/).

Sources consultées le 16 octobre 2026. Les formules simplifiées, l’interface et les scénarios NEREIS sont des choix propres à ce projet.
