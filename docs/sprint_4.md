# Sprint 4 — Validation et livraison

## Exécution locale

| Contrôle | Résultat observé |
| --- | --- |
| `python -m pytest -v` | 42 réussis, 0 échec. |
| `python -m pytest --cov=src --cov-report=term-missing` | 42 réussis, 95,89 % de couverture du moteur, branches comprises. |
| `python -m ruff check .` et `python -m ruff format --check .` | Réussis. |
| `python -m pip check` | Aucune dépendance incohérente. |
| Docker Engine 29.9.3, Compose 5.7.0 | Configuration, construction et démarrage réussis. Conteneur sain sur `127.0.0.1:8501`. HTTP 200 pour la page et la route de santé. |
| Navigateur Edge | Tableau de bord rendu en 1440 × 1000 et 390 × 844 avec KPI issus des données. |
| Notebook | Quatre cellules de code exécutées, cohérence du CSV avec les métadonnées et production Plotly vérifiées. |
| Tectonic 0.17.0 | Rapport de 5 pages et présentation Beamer de 12 diapositives compilés en PDF. Le compilateur a signalé l’absence de configuration Fontconfig sous Windows, avec un code de sortie nul. |
| GitHub Actions | Workflow versionné. Exécution distante en attente d’une publication. |

## Audit

Les modules métier s’exécutent sans Streamlit. La génération refuse les tailles hors périmètre, la validation vérifie les relations sur les facteurs déjà connus, et le vecteur RSA de référence contrôle séparément le chiffrement et le déchiffrement. Les tests couvrent aussi les limites de taille, le scénario d’épuisement du générateur, les clés dupliquées, les dépassements de budget et les entrées invalides.

Le service Docker utilise un utilisateur non privilégié et publie son port sur la boucle locale. Les mesures, paramètres publics et résultats agrégés sont les seules données du laboratoire exportées par l’application. Le vecteur de test contient ses paramètres pédagogiques sous `data/test_vectors/`.

Se reporter à [l’état du projet](PROJECT_STATUS.md) pour la recette et les limites.
