# Sprint 9 · Finalisation scientifique et recette académique

Le point de départ `3d06661` est reproduit sur une copie isolée avec **126 tests réussis et 95,99 %** de couverture de `src`, branches comprises. Le travail est réalisé sur `feature/final-scientific-validation`.

## Avant et après

| Avant | Après |
| --- | --- |
| Le générateur proposait les premiers proches et des scénarios sans seuil d’éloignement. | Le scénario « Premiers éloignés » garantit une distance supérieure à 32 aux six tailles pédagogiques. Le seuil de proximité reste fixé à 32 inclus. |
| Les archives regroupaient 940 opérations RSA et 60 démonstrations supervisées. | Les archives sont préservées. Une collecte reproductible compare les deux scénarios sur 96 clés et 480 observations d’opérations RSA effectivement exécutées. |
| Calculs RSA affichait le texte issu du déchiffrement. | L’élève peut comparer ce texte à une référence saisie. Le formulaire est associé à la clé et au message. |
| Le défi d’entraînement était disponible avec un score persistant. | La page et la documentation indiquent explicitement l’état du défi officiel, en attente des données de l’enseignant. |

## Résultats scientifiques

La collecte utilise huit essais par scénario et taille, avec la graine 9019. Les 480 observations satisfont les vérifications et le budget de 250 ms évalué après exécution. Le processus supervisé a duré 2,3656 s, sous le délai de 30 s. Le budget postérieur à l’opération et le délai du processus sont deux mesures distinctes.

| Opération à 24 bits | Premiers proches, médiane en µs (n = 8) | Premiers éloignés, médiane en µs (n = 8) |
| --- | ---: | ---: |
| Génération | 37,10 | 65,80 |
| Audit local | 15,30 | 32,70 |
| Chiffrement | 20,85 | 47,40 |
| Déchiffrement | 29,85 | 65,80 |
| Aller-retour | 50,65 | 114,35 |

La sélection des facteurs diffère entre les deux scénarios. Les médianes dépendent aussi du poste et des valeurs générées. L’aller-retour couvre les deux phases du même essai. Les mesures ne permettent pas d’isoler un effet causal de la distance ni d’estimer une durée d’attaque. [Mesures brutes](../data/results/sprint_9_spacing/benchmark.csv) · [Résumé](../data/results/sprint_9_spacing/summary.csv) · [Protocole](../data/results/sprint_9_spacing/metadata.json)

Les exercices distinguent le reste nul du reste non nul, les facteurs fournis des valeurs calculées et le PGCD commun du témoin copremier. Le déchiffrement de référence restitue le message 42. Les tests de supervision vérifient l’arrêt du processus, les traces partielles et la conservation d’un export préexistant.

## Livrables

- Rapport LaTeX et PDF archivés hors dépôt · modèle, conditions de vérification et d’échec, tableaux, graphes et recommandations de génération.
- Présentation Beamer et PDF archivés hors dépôt · équivalent PowerPoint pour la soutenance.
- [Méthodologie](methodology.md), [architecture](architecture.md), [README](../README.md) et [notebook](../notebooks/experimental_analysis.ipynb) · commande de collecte, format des résultats, deux graphiques Plotly.
- La vidéo de démonstration était en attente d’enregistrement à ce jalon.
- [État du défi officiel](final_challenge.md) et [matrice de recette](ACCEPTANCE_REPORT.md).

## Critères ouverts

| Identifiant | Blocage |
| --- | --- |
| REC-03 | La vérification de candidats est disponible. La recherche automatisée de facteurs reste indisponible. |
| REC-04 | Les identités vérifient des valeurs déjà détenues. La recherche de facteurs par Fermat reste indisponible. |
| REC-05 | Euclide fonctionne sur des opérandes de cours et l’audit détecte un facteur connu réutilisé. L’extraction de facteurs à partir de modules publics reste indisponible. |
| REC-06 | Les relations et le déchiffrement utilisent les paramètres privés détenus. Leur reconstruction reste indisponible. |
| REC-08 | L’arrêt des démonstrations et du lot de mesures est vérifié. L’arrêt d’attaques reste hors du périmètre exécuté. |
| REC-12 | L’entraînement est validé. Le défi officiel dépend du jeu inédit de l’enseignant et de la récupération de clé. |


## Recette technique

| Vérification | Preuve |
| --- | --- |
| Pytest et couverture | 141 tests réussis et 96,02 % de couverture de `src`, branches comprises. Les 126 cas de référence sont conservés. Le scénario éloigné étend six cas paramétrés et neuf autres cas couvrent le Sprint 9. |
| Qualité | Ruff, contrôle du formatage et `pip check` réussis. |
| Navigateur Edge | Vue d’ensemble, Générateur, Audit, Calculs, Mesures, Rapports et Défi ouverts en français dans le conteneur. Le même identifiant d’observation est visible dans les cinq vues liées. |
| Docker Compose isolé | Configuration, construction et démarrage réussis. Conteneur sain. Racine et route de santé HTTP 200. |
| Persistance | Cinq clés créées via le navigateur. L’actualisation et le redémarrage Docker restituent les cinq clés et les mesures. Une ancienne clé retrouve son message. La suppression explicite de la cinquième clé préserve les autres. Les tests Python couvrent les propriétés des cinq scénarios. |
| Supervision | Le test réel avec un délai de 1 ms interrompt le processus de comparaison et conserve l’export témoin. Les tests de démonstration vérifient les plafonds et les traces partielles. |
| Données et notebook | 480 lignes CSV et JSON équivalentes, 96 identifiants distincts. Toutes les cellules de calcul du notebook ont été exécutées et deux figures Plotly construites. |
| Compilation | Rapport et présentation PDF recompilés localement avec Tectonic à partir des données mesurées. |

Le conteneur habituel et son volume ont été conservés. Le volume temporaire a servi exclusivement à la recette et a été retiré en fin de parcours. SQLite, ses journaux et la clé de protection sont exclus de Git.

## Captures Edge

- [Audit et exercices](images/sprint9-audit.png)
- [Vérification du déchiffrement](images/sprint9-calculs.png)
- [Comparaison des écarts](images/sprint9-mesures.png)
- [Rapports du catalogue](images/sprint9-rapports.png)
- [État du défi officiel](images/sprint9-defi.png)

## Inventaire des 37 fichiers modifiés

- Application · [libellés](../app/components/shared.py), [graphiques d’archives](../app/components/charts.py), [Générateur](../app/pages/01_RSA_Generator.py), [Calculs RSA](../app/pages/03_Key_Recovery.py), [Mesures](../app/pages/04_Benchmark.py), [Défi](../app/pages/05_Challenge.py), [Rapports](../app/pages/06_Reports.py).
- Moteur et scripts · [modèles](../src/models.py), [générateur RSA](../src/rsa/keygen.py), [benchmark](../src/benchmark/runner.py), [outil de collecte](../scripts/run_benchmark.py), [ancien point d’entrée LaTeX, suspendu](../scripts/prepare_report.py), [tests de recette](../tests/test_final_scientific_validation.py).
- Données · [CSV](../data/results/sprint_9_spacing/benchmark.csv), [JSON](../data/results/sprint_9_spacing/benchmark.json), [résumé](../data/results/sprint_9_spacing/summary.csv), [métadonnées](../data/results/sprint_9_spacing/metadata.json), [notebook](../notebooks/experimental_analysis.ipynb).
- Documentation · [README](../README.md), [audit final](FINAL_AUDIT.md), [matrice REC](ACCEPTANCE_REPORT.md), [statut](PROJECT_STATUS.md), [architecture](architecture.md), [méthodologie](methodology.md), [défi officiel](final_challenge.md) et ce journal.
- Soutenance · rapport LaTeX, PDF, résultats LaTeX et présentation archivés hors dépôt au Sprint 10. Les cinq captures ci-dessus restent actives. [Détails](sprint_10.md)
