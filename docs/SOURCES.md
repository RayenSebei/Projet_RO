# Sources, données et licences

Consultation : 16 octobre 2026.

## Sources fournies avec le sujet

- https://or.engineeringcodehub.com/en/latest/ — structure pédagogique de programmation linéaire et entière, consultée.
- https://educnet.enpc.fr/file.php/297/CoursROPonts.pdf — document accessible, 177 pages ; ne pas prétendre que tous ses chapitres ont été reproduits dans le projet.
- https://pagesperso.g-scop.grenoble-inp.fr/~braunern/RO.pdf — document accessible, 345 pages. Le suffixe « Projet » accolé à l’URL dans le message initial a été retiré.

## Références du projet

- OMI, « New sulphur emission limits enter into effect in the Mediterranean », 1er mai 2025 : https://www.imo.org/en/MediaCentre/Pages/WhatsNew-2254.aspx.
- Mannarini, G., Salinas, M. L., Carelli, L., Petacco, N. et Orović, J. (2024), « VISIR-2: ship weather routing in Python », *Geoscientific Model Development*, 17, 4355–4382 : https://doi.org/10.5194/gmd-17-4355-2024. Article publié sous CC BY 4.0. Aucun tableau ou figure de l’article n’est copié dans NEREIS.
- SciPy, interface MILP de HiGHS : https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html.
- Neo4j, connexion : https://neo4j.com/docs/python-manual/current/connect/ ; requêtes paramétrées : https://neo4j.com/docs/python-manual/current/query-simple/.
- Natural Earth, fond mondial simplifié au 1:110m, domaine public : https://www.naturalearthdata.com/about/terms-of-use/. Fichier original distribué par https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson.
- Polices facultatives Google Fonts : DM Sans et Manrope. Les fichiers ne sont pas redistribués ; une police système prend le relais sans réseau.

## Ce qui n’est pas issu d’une source opérationnelle

Le fichier `data/mediterranean.json` est un jeu synthétique propre au projet. Les coordonnées approximatives situent des ports connus, mais les profondeurs, capacités, fenêtres, distances, gabarits des navires et prix ne doivent pas être cités comme caractéristiques réelles de ces ports ou de navires existants.

La météo est constante par zone et régime, sans date de collecte externe. Les coefficients de vitesse, résistance, charge hôtelière, inconfort et le facteur de CO₂ sont des hypothèses de démonstration. Aucun fournisseur de prévisions ni API de suivi AIS n’est connecté.

La liste Scopus demandée par l’enseignant n’a pas été reçue. L’article proposé n’a donc pas été vérifié contre cette liste.
