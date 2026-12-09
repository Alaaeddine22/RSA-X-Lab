# État de RSA-X-Lab

Le Sprint 5 a été validé localement le 9 décembre 2026 sur `feature/scientific-completion`, à partir de `main` à `d76addb`. Le rapport de départ est dans [Sprint 4](sprint_4.md). La vérification de référence a retrouvé 42 tests réussis, 95,89 % de couverture et un conteneur sain. La branche de travail compte 50 tests réussis et 96,31 % de couverture du moteur, branches comprises. [Audit et recette du Sprint 5](sprint_5.md)

La collecte distingue la génération, l’audit des paramètres, le chiffrement, le déchiffrement et l’aller-retour. L’audit et les vérifications pédagogiques restent disponibles pour les facteurs déjà connus. Les calculs sur exemples fixes ne lancent aucune expérience de cryptanalyse. Le défi porte sur le chiffrement modulaire.

| Critère | Statut | Preuve ou limite |
| --- | --- | --- |
| REC-01 | PASS | Six tailles pédagogiques et référence OAEP 2048 bits. [Tests](../tests/test_keygen.py) |
| REC-02 | PASS | RSA entier, UTF-8, OAEP et vecteur déterministe validés. [Tests](../tests/test_encryption.py) · [Vecteur](../tests/test_reference_vector.py) |
| REC-03 | BLOCKED | Trois divisions sur des opérandes fixes. Recherche automatisée de diviseurs RSA indisponible. |
| REC-04 | BLOCKED | Identité vérifiée à partir de facteurs publiés. Factorisation automatisée indisponible. |
| REC-05 | BLOCKED | Deux PGCD fixes calculés. Analyse de modules publics pour en extraire un facteur indisponible. |
| REC-06 | BLOCKED | Relations RSA vérifiées avec les paramètres privés connus. Reconstruction depuis des paramètres publics indisponible. |
| REC-07 | PASS | Entrées invalides, épuisement de la génération et dépassements testés. [Tests historiques](../tests/test_benchmark.py) · [Mesures par phase](../tests/test_split_benchmark.py) |
| REC-08 | BLOCKED | Plafond de génération à 512 essais. Budget mesuré après l’opération. Aucun arrêt d’attaque en cours. |
| REC-09 | PASS | Protocole de collecte reproductible pour les opérations livrées, à raison de dix lots par combinaison applicable. [Méthodologie](methodology.md) |
| REC-10 | PASS | 940 lignes dans 94 groupes. Graphiques par opération, sans chronométrage de cryptanalyse. [Statistiques](../data/results/summary.csv) |
| REC-11 | PASS | Sept vues parcourues. Indications de périmètre, vecteur de cours, défi et filtres vérifiés. [Tests](../tests/test_integration.py) |
| REC-12 | BLOCKED | Le défi de chiffrement fonctionne. Le scénario initial de récupération demeure indisponible. [Test](../tests/test_challenge.py) |
| REC-13 | PASS | CSV et JSON cohérents, filtrables et téléchargeables. [CSV](../data/results/benchmark.csv) · [JSON](../data/results/benchmark.json) |
| REC-14 | PASS | 50 tests réussis, couverture du moteur de 96,31 %, Ruff et pip check réussis. [Recette](sprint_5.md) |
| REC-15 | PASS | Configuration, construction et démarrage vérifiés. HTTP 200 et vecteur testé dans le conteneur. [Recette](sprint_5.md) |
| REC-16 | PASS | Documentation mise à jour pour le périmètre livré et les objectifs en attente. [Contrats](interface_contract.md) · [Sécurité](security.md) |
| REC-17 | PASS | [Rapport PDF de 5 pages](report/main.pdf) et [présentation PDF de 12 diapositives](report/presentation.pdf). |
| REC-18 | PASS | Travail versionné sur la branche dédiée. `main` conservée à `d76addb`. Publication et CI distante en attente. |

## Reprise

Les objectifs de cryptanalyse automatisée restent ouverts. La procédure et les données de reproduction sont accessibles depuis le [README](../README.md). Le [script de démonstration](demo_video.md) est prêt à enregistrer.
