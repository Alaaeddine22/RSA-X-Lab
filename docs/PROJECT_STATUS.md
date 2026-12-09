# État de RSA-X-Lab

Validation locale du 9 décembre 2026. Quatre scénarios, sept vues Streamlit, 42 tests réussis, 95,89 % de couverture du moteur et un conteneur sain. Le journal des étapes est disponible dans [Sprint 0](sprint_0.md), [Sprint 1](sprint_1.md), [Sprint 2](sprint_2.md), [Sprint 3](sprint_3.md) et [Sprint 4](sprint_4.md).

Le périmètre implémenté porte sur la génération, l’usage des clés générées, le contrôle défensif et le chronométrage des opérations. La division d’essai, Fermat et le PGCD sont expliqués dans des exemples annotés. Le benchmark porte sur la génération, l’audit et l’aller-retour. Le défi demande de calculer un chiffré à partir d’un message entier public.

| Critère | Statut | Preuve ou limite |
| --- | --- | --- |
| REC-01 | PASS | Trois scénarios de 16 à 64 bits et référence OAEP 2048 bits. [Tests](../tests/test_keygen.py) |
| REC-02 | PASS | Aller-retour RSA entier, UTF-8 et OAEP. [Tests](../tests/test_encryption.py) · [Vecteur](../tests/test_reference_vector.py) |
| REC-03 | BLOCKED | Division d’essai illustrée dans le rapport. Recherche automatisée d’un facteur hors périmètre. |
| REC-04 | BLOCKED | Identité de Fermat illustrée. Factorisation automatisée hors périmètre. |
| REC-05 | BLOCKED | PGCD illustré. L’audit vérifie uniquement les facteurs déjà détenus par le générateur. |
| REC-06 | BLOCKED | La récupération de clé privée depuis les paramètres publics est hors périmètre. |
| REC-07 | PASS | Entrées invalides, absence de clé et dépassement gérés sur les opérations livrées. [Tests de benchmark](../tests/test_benchmark.py) |
| REC-08 | BLOCKED | Génération bornée à 512 essais. Mesure du budget après chaque opération. L’arrêt strict des attaques en cours d’exécution est hors périmètre. |
| REC-09 | PASS | Graine fixe et 10 répétitions, contrôle de reproductibilité du corpus de mesure livré. [Méthodologie](methodology.md) |
| REC-10 | PASS | 560 observations mesurées. Graphiques Plotly et figure LaTeX construits à partir des résultats. [Statistiques](../data/results/summary.csv) |
| REC-11 | PASS | Sept pages parcourues avec Streamlit AppTest et tableau de bord vérifié dans Edge. [Tests](../tests/test_integration.py) |
| REC-12 | BLOCKED | Parcours de récupération hors périmètre. Le défi de chiffrement modulaire livré a été validé. [Tests](../tests/test_challenge.py) |
| REC-13 | PASS | Exports CSV et JSON générés et reliés à l’interface. [CSV](../data/results/benchmark.csv) · [JSON](../data/results/benchmark.json) |
| REC-14 | PASS | 42 tests, couverture de 95,89 %, Ruff et pip check réussis. [Validation](sprint_4.md) |
| REC-15 | PASS | Image construite et conteneur sain. HTTP 200 sur localhost:8501. [Validation](sprint_4.md) |
| REC-16 | PASS | Architecture, contrats, méthodologie, sécurité et guide utilisateur disponibles pour le périmètre livré. |
| REC-17 | PASS | [Rapport PDF](report/main.pdf) et [présentation PDF de 12 diapositives](report/presentation.pdf) compilés. |
| REC-18 | PASS | Commits et branches assemblés en local. Le dépôt distant attend sa première publication. |

## Reprise

La branche `main` contient la livraison locale. Les branches `develop`, `feature/rsa-core`, `feature/attacks` et `feature/analytics-ui` retracent le développement. `origin` vise le dépôt GitHub officiel. Aucun push n’a été effectué. Les commandes de lancement et de reproduction sont dans le [README](../README.md).

La [présentation](report/presentation.tex) et le [script vidéo](demo_video.md) accompagnent le rapport. Le script vidéo compte deux minutes et reste à enregistrer.
