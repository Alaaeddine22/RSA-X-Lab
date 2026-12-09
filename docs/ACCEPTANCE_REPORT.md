# Recette finale RSA-X-Lab

Les statuts sont évalués sur le libellé du cahier des charges. Les calculs de cours et la supervision des opérations disponibles sont vérifiés séparément des objectifs de cryptanalyse.

| Identifiant | Exigence initiale | Statut | Fichier et preuve | Test ou limite |
| --- | --- | --- | --- | --- |
| REC-01 | Génération RSA mathématiquement valide | PASS | [Génération](../src/rsa/keygen.py) · six tailles et référence OAEP 2048 bits | [Tests de génération](../tests/test_keygen.py). |
| REC-02 | Chiffrement et déchiffrement corrects | PASS | [Chiffrement](../src/rsa/encryption.py) · UTF-8 et OAEP | [Tests de chiffrement](../tests/test_encryption.py) · [Vecteur](../tests/test_reference_vector.py). |
| REC-03 | Factorisation naïve validée | BLOCKED | [Catalogue](../src/lessons.py) · trois divisions sur 221 à diviseurs annoncés | [Traces](../tests/test_lessons.py). La recherche automatisée de facteurs reste exclue du périmètre de sécurité. |
| REC-04 | Méthode de Fermat validée | BLOCKED | [Catalogue](../src/lessons.py) · deux identités vérifiées aux distances 4 et 12 | [Traces](../tests/test_lessons.py). Les facteurs sont donnés à l’avance. La recherche automatisée reste exclue. |
| REC-05 | Attaque PGCD validée | BLOCKED | [Catalogue](../src/lessons.py) · PGCD 11 et 1 sur deux paires fixes | [Traces](../tests/test_lessons.py). L’analyse d’un lot de clés publiques pour en extraire des facteurs reste exclue. |
| REC-06 | Reconstruction de la clé privée | BLOCKED | [Vecteur publié](../data/test_vectors/rsa.json) · relations vérifiées avec p, q et d déjà fournis | [Tests du vecteur](../tests/test_education.py). Reconstruction depuis les paramètres publics exclue. |
| REC-07 | Gestion des scénarios d’échec | PASS | [Supervision](../src/execution.py) · erreurs explicites pour le périmètre exécutable | [Délai, processus et entrées](../tests/test_lessons.py) · [Benchmark](../tests/test_benchmark.py). |
| REC-08 | Respect des limites d’exécution | BLOCKED | [Supervision](../src/execution.py) · arrêt réel du processus des tâches disponibles | [Processus arrêté](../tests/test_lessons.py) · [Export préservé](../tests/test_demo_benchmark.py). Le critère initial couvre un moteur de cryptanalyse indisponible. |
| REC-09 | Benchmark reproductible | PASS | [Protocole](methodology.md) · opérations RSA historiques et paramètres de collecte consignés dans les exports | [Reproductibilité](../tests/test_benchmark.py) · [Collecte](../tests/test_demo_benchmark.py). Le protocole mesure les opérations disponibles. |
| REC-10 | Graphiques issus des résultats réels | PASS | [Vue Mesures](../app/pages/04_Benchmark.py) · 940 observations historiques et 60 nouvelles | [Filtres](../tests/test_sprint6_ui.py). Zéro mesure de cryptanalyse. |
| REC-11 | Interface Streamlit fonctionnelle | PASS | [Navigation](../app/Home.py) · sept vues | [Navigation et régression](../tests/test_integration.py) · [Nouveaux parcours](../tests/test_sprint6_ui.py). |
| REC-12 | Challenge RSA opérationnel | BLOCKED | [Défis](../app/pages/05_Challenge.py) · chiffrement et quatre questions corrigées avec score | [Tests des exercices](../tests/test_exercises.py). Le scénario initial de récupération de clé dépend de REC-06. |
| REC-13 | Export CSV et JSON | PASS | [CSV des démonstrations](../data/results/demonstrations.csv) · [JSON](../data/results/demonstrations.json) | [Exports et interruption](../tests/test_demo_benchmark.py) et comparaison directe des fichiers. |
| REC-14 | Tests et linting réussis | PASS | [Preuve de recette](../data/results/validation.json) · tests, couverture et Ruff | [Journal d’exécution](sprint_6.md). |
| REC-15 | Docker validé | PASS | [Compose](../compose.yaml) · image et service publiés sur la boucle locale | [Healthcheck, HTTP et parcours](sprint_6.md). |
| REC-16 | Documentation complète | PASS | [Audit](FINAL_AUDIT.md) · [Guide](user_guide.md) · [Contrats](interface_contract.md) | Les limites des modules indisponibles sont documentées. |
| REC-17 | Rapport académique préparé | PASS | [Rapport PDF](report/main.pdf) · [Présentation PDF](report/presentation.pdf) | Sources LaTeX recompilées avec les résultats de collecte. |
| REC-18 | Dépôt prêt à être publié | PASS | Branche locale `feature/final-validation`, historique de `main` préservé | Contrôle Git final. Fusion et publication en attente de validation humaine. |
