# Sprint 11 · Vérifications classiques et quantiques

Point de départ `9132f25`, avec 158 tests réussis, 94,83 % de couverture de `src` et une recette à 12 PASS et 6 BLOCKED. Les modifications sont faites sur `feature/classical-quantum-completion`.

| Avant | Après |
| --- | --- |
| Le circuit recevait la période et ses mesures étaient comparées aux pics attendus. | Une estimation issue des comptages est affichée et exportée séparément de la période fournie. Une mesure insuffisante peut produire un résultat indéterminé. |
| Les trois calculs classiques et la simulation Aer étaient répartis entre plusieurs vues. | Audit décrit les quatre méthodes et leurs limites. Mesures présente les observations classiques et quantiques dans deux tableaux avec leurs unités, paramètres et statuts. |
| Calculs RSA présentait les relations et le résultat du déchiffrement. | La page identifie les données publiées, les paramètres générés, les calculs effectués et les éléments enregistrés. |
| Le défi contenait des exercices RSA et d’exponentiation. | Six questions scientifiques complètent le parcours. Leur score d’entraînement est enregistré dans SQLite à part du score d’exponentiation. |

## Résultats mesurés

### Vérifications classiques archivées

| Méthode | Observations | Étapes observées | Médiane de calcul (µs) |
| --- | ---: | --- | ---: |
| Division de candidats fournis | 10 | 3 | 15,40 |
| Identité de Fermat sur facteurs connus | 20 | 2 | 20,10 |
| PGCD d’Euclide sur deux paires pédagogiques | 20 | 3 ou 6 | 30,50 |

Les 50 vérifications sont toutes terminées. Le tableau regroupe les observations par opération, même lorsque les opérandes changent. Il décrit le travail des exercices sur leurs paramètres d’origine. Le vecteur RSA compte dix vérifications distinctes qui restent dans l’archive. [Observations de référence](../data/results/demonstrations.json)

Avec un plafond d’une étape, la division a rendu `221 = 11 × 20 + 1` puis s’est arrêtée avec le statut `ITERATION_LIMIT`. Avec un délai de 1 ms, le processus supervisé a été interrompu et n’a retourné aucune trace. Le temps du processus inclut son démarrage et sa récupération après l’arrêt. [Tests de supervision](../tests/test_lessons.py)

### Simulation Aer sur cycles fournis

| Exemple de cours | Période fournie | Période estimée | Mesures dans la grille retenue | Qubits | Durée Aer sous Windows |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15 | 4 | 4 | 512/512 (100 %) | 8 | 34,88 ms |
| 21 | 6 | 6 | 405/512 (79,1 %) | 9 | 20,55 ms |

Python 3.12.10, Qiskit 2.2.3, Aer 0.17.2 sur CPU, graine 202610. L’estimation utilise seulement les comptages du circuit de cours sur une grille à 64 cases. Les seuils de sélection sont décrits dans le guide. Un histogramme concentré sur une seule case et un histogramme uniforme ont été rejetés dans les tests. Les valeurs 4 et 6 étaient déjà encodées dans les circuits avant exécution. [Guide quantique](quantum_lab.md) · [Tests](../tests/test_classical_quantum_completion.py)

Sur les références publiques, les produits donnés sont 3 × 5 = 15 et 3 × 7 = 21. Avec la base de cours 2 et la période fournie, les valeurs de x sont 4 et 8. Les restes de x² − 1 sont nuls modulo les nombres de référence. Le contrôle arithmétique utilise la période fournie et aucune tentative de récupération de facteurs ne suit l’estimation.

## Critères ouverts

| Critère | Preuve disponible | Partie manquante |
| --- | --- | --- |
| REC-03 | Trois divisions avec candidats annoncés, dont un reste non nul. | Recherche automatique des facteurs par division d’essai. |
| REC-04 | Identités de Fermat à partir de facteurs connus et de distances 4 et 12. | Recherche automatique des facteurs par Fermat. |
| REC-05 | Traces d’Euclide de paires copremière et à facteur commun, audit des facteurs détenus. | Extraction automatisée de facteurs depuis des lots de modules publics. |
| REC-06 | Totient, produit modulaire et déchiffrement avec les paramètres détenus. | Reconstruction des paramètres privés. |
| REC-08 | Arrêt de processus, plafonds et exécutions Aer interrompues vérifiés. | Arrêt vérifié sur une expérience de cryptanalyse. |
| REC-12 | Exercices et scores persistants. | Évaluation du défi inédit sur les données de l’enseignant, encore absentes. |

Les durées sous Aer décrivent une simulation classique sur CPU. La comparaison n’attribue aucune durée à une attaque classique ou à une exécution sur un ordinateur quantique physique. Les 18 critères et leurs libellés d’origine sont conservés. [Matrice de recette](ACCEPTANCE_REPORT.md)


## Recette technique

| Contrôle | Résultat vérifié |
| --- | --- |
| Pytest et couverture | 164 tests réussis, dont les 158 d’origine. Couverture de src avec les branches à 95,00 %. Les processus enfants font l’objet de tests d’exécution et restent hors de l’instrumentation de couverture. |
| Qualité | Ruff, contrôle du formatage et pip check réussis. |
| Docker Compose | Configuration, construction et démarrage du projet de recette isolé réussis. Le conteneur était sain. Les routes / et /_stcore/health ont répondu HTTP 200. |
| Edge et persistance | Huit vues vérifiées. Le message RSA, les deux simulations et le score scientifique de 1/1 ont été retrouvés après actualisation et redémarrage. |
| Sauvegarde académique | Les sept empreintes SHA-256 de l’archive existante correspondent. Le générateur reste désactivé et la recette n’a créé aucun support académique. |

Dans le conteneur de recette, Aer a donné les mêmes comptages qu’en local avec la même graine. Les durées propres aux deux exécutions Docker étaient 107,85 ms pour 15 et 29,81 ms pour 21. Ces deux mesures unitaires varient selon le poste et sa charge. Le conteneur et le volume d’essai ont été retirés après la recette. Le conteneur habituel et son volume sont conservés.

## Captures Edge

- [Audit des clés et observation classique](images/sprint11-audit.png)
- [Laboratoire quantique](images/sprint11-quantique.png)
- [Période fournie, estimation et histogramme](images/sprint11-histogramme.png)
- [Mesures Aer](images/sprint11-mesures.png)
- [Quiz et score enregistré](images/sprint11-defi.png)

## Fichiers modifiés

- Application · [Audit](../app/pages/02_Attack_Center.py), [Calculs RSA](../app/pages/03_Key_Recovery.py), [Mesures](../app/pages/04_Benchmark.py), [Défi](../app/pages/05_Challenge.py), [Laboratoire quantique](../app/pages/07_Quantum_Lab.py), [présentation des méthodes](../app/components/scientific_methods.py), [résultats Aer](../app/components/quantum_results.py) et [interface du quiz](../app/components/scientific_challenge.py).
- Moteur et stockage · [questions scientifiques](../src/challenge/science.py), [catalogue SQLite](../src/lab_store.py), [estimation](../src/quantum/metrics.py) et [exports](../src/quantum/export.py).
- Tests · [régressions classiques et quantiques](../tests/test_classical_quantum_completion.py).
- Documentation · [README](../README.md), [statut](PROJECT_STATUS.md), [matrice](ACCEPTANCE_REPORT.md), [audit](FINAL_AUDIT.md), [guide quantique](quantum_lab.md), ce journal et les cinq captures.
