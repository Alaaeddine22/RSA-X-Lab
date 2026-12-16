# RSA-X-Lab

**Break the weakness, not the algorithm.**

[![Validation GitHub Actions](https://github.com/Alaaeddine22/RSA-X-Lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Alaaeddine22/RSA-X-Lab/actions/workflows/ci.yml)
[![Version Git](https://img.shields.io/github/v/tag/Alaaeddine22/RSA-X-Lab?label=version)](https://github.com/Alaaeddine22/RSA-X-Lab/tags)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

Laboratoire francophone de cryptographie appliquée. RSA-X-Lab montre comment la taille du module, la proximité des facteurs et la réutilisation d’un nombre premier affectent des clés synthétiques. Il permet de générer les clés, vérifier les relations RSA, mesurer les opérations reproductibles et étudier leurs limites.

**Livraison finale validée sous Windows.** Les huit vues ont été vérifiées dans Microsoft Edge. Le laboratoire couvre les opérations RSA, la recherche de facteurs sur les clés synthétiques de 16 et 24 bits et la simulation modulaire pour 15 et 21. [Validation Windows](docs/FINAL_VALIDATION.md) · [Matrice de recette](docs/ACCEPTANCE_REPORT.md)

## Aperçu

![Vue d’ensemble de RSA-X-Lab avec les indicateurs de recette](docs/images/tableau-de-bord.png)

![Sélection et exécution d’un exemple fixe dans la vue Audit des clés](docs/images/demonstration.png)

## Fonctionnalités

| Vue | Fonction |
| --- | --- |
| Vue d’ensemble | Indicateurs tirés des observations et de la dernière recette locale. |
| Générateur RSA | Clés synthétiques de 16 à 64 bits, référence OAEP de 2048 bits, chiffrement et déchiffrement UTF-8. |
| Audit des clés | Contrôles, atelier et recherche supervisée sur les clés générées de 16 ou 24 bits. |
| Calculs RSA | Vérification des relations RSA et validation indépendante des résultats de recherche, avec restitution du message de cours. |
| Mesures | Filtres par opération, scénario et taille, graphiques et exports CSV et JSON. |
| Défi RSA | Exercice de chiffrement entier et quatre questions corrigées, avec score de session. |
| Rapports | Accès aux mesures, aux métadonnées et aux recommandations. |
| Laboratoire quantique | Estimation de phase et recherche modulaire pour 15 et 21 avec Qiskit Aer. |

## Architecture et technologies

- `src/rsa/`, `src/lessons.py` et `src/execution.py` gèrent la génération, les calculs sur vecteurs fixes et la supervision des processus. Python 3.12, SymPy et Cryptography assurent les opérations métier.
- `app/` présente les huit vues avec Streamlit, Pandas et Plotly. Les scripts publient des données CSV et JSON que l’application et le notebook peuvent lire.
- Pytest, pytest-cov, Ruff et GitHub Actions contrôlent le projet. Docker Compose installe et exécute le service local. [Architecture](docs/architecture.md) · [Contrats](docs/interface_contract.md)

## Installation et démarrage

### Docker

```powershell
docker compose config
docker compose build
docker compose up -d --wait --wait-timeout 120
docker compose ps
docker compose exec -T lab python -m src.runtime_smoke --http
```

Le service est accessible sur [localhost:8501](http://localhost:8501). Le port hôte peut être changé avec `RSA_X_LAB_PORT`.

### Python sous PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

## Tests et qualité

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m pytest --cov=src --cov-branch --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check
```

La recette Windows de référence a exécuté **192 tests avec succès** et atteint **94,43 % de couverture avec branches** de `src`. La répétition dans le clone de publication a également réussi les 192 tests et mesuré 94,38 %. Ruff, le contrôle du formatage et `pip check` ont réussi. Docker Compose a déclaré le service `healthy` et le test de fonctionnement en conteneur a réussi. [Détail de la validation](docs/FINAL_VALIDATION.md)

## Résultats expérimentaux

Le dépôt contient **1 000 observations**. Le lot de 940 lignes couvre la génération, l’audit, le chiffrement, le déchiffrement et l’aller-retour. Les 60 lignes supplémentaires couvrent des démonstrations mathématiques exécutées sur un catalogue fixe. Ces deux jeux correspondent à 190 lots RSA et 60 exécutions pédagogiques. [Mesures RSA](data/results/benchmark.csv) · [Démonstrations](data/results/demonstrations.csv) · [Méthodologie](docs/methodology.md) · [Notebook](notebooks/experimental_analysis.ipynb)

```powershell
.\.venv\Scripts\python.exe -m scripts.run_benchmark --trials 10 --seed 314159 --budget-ms 250 --deadline-ms 30000 --output .venv/reproduction
.\.venv\Scripts\python.exe -m scripts.run_demonstrations --trials 10 --deadline-ms 3000 --iteration-limit 16 --output .venv/reproduction
```

## Limites et suite du travail

À l'origine, six exigences étaient ouvertes. Le Sprint 14 traite cinq de ces exigences sur les petites clés du laboratoire. Le défi officiel reste à fournir par l’enseignant ; les autres tailles, modules externes et clés réelles restent hors périmètre. [État du projet](docs/PROJECT_STATUS.md) · [Sécurité](docs/security.md)

La feuille de route prévoit de consolider la reproductibilité sur plusieurs machines, de suivre la CI et de maintenir un relevé explicite des exigences ouvertes.

## Équipe et licence

Alaaeddine Khassali · Reda Chouikh · Mohamed Wadi

Code source distribué sous licence MIT. [Texte de la licence](LICENSE)

## Catalogue du Sprint 8

La branche locale `feature/scientific-integration` relie cinq vues à une clé et une observation persistantes. Les vérifications de la clé générée utilisent ses entiers exacts. Les exercices indépendants conservent leurs propres opérandes. Les exports CSV et JSON de Rapports portent sur une observation, une clé ou un lot et contiennent uniquement leurs champs publics.

Le catalogue utilise SQLite et le volume Docker `lab-data`. Le parcours de défi propose trois niveaux et conserve ses scores. Les 1 000 observations archivées restent distinctes des nouvelles mesures locales. À ce jalon historique, six critères demeuraient ouverts. [Journal du Sprint 8](docs/sprint_8.md) · [Recette](docs/ACCEPTANCE_REPORT.md)

## Comparaison scientifique du Sprint 9

Le générateur propose des premiers proches ou éloignés selon le seuil pédagogique de 32. Mesures et Rapports consultent une collecte séparée de 480 observations. Les archives restent disponibles. Le cahier des charges, les vérifications et les critères ouverts figurent dans l’audit final. [Audit](docs/FINAL_AUDIT.md) · [Défi officiel](docs/final_challenge.md)

Depuis la racine du dépôt, avec l’environnement Python du projet :

```powershell
python -m scripts.run_benchmark --compare-spacing --trials 8 --seed 9019 --budget-ms 250 --deadline-ms 30000
```

La collecte écrit dans data/results/sprint_9_spacing. Utilisez --output pour conserver une répétition dans un dossier séparé. La graine reproduit les données de génération, tandis que les durées dépendent du poste. [Notebook](notebooks/experimental_analysis.ipynb) · [Protocole](docs/methodology.md)

## Laboratoire quantique

La huitième vue simule l’estimation de phase de deux cycles connus, associés aux exemples de cours 15 et 21. Qiskit et Aer produisent des comptages sur CPU et le catalogue SQLite en conserve l’historique. La séparation entre les mesures RSA et celles du simulateur est maintenue dans Mesures et Rapports. [Guide](docs/quantum_lab.md) · [Recette](docs/sprint_10.md)

La génération des supports académiques est suspendue jusqu’à autorisation explicite. Une sauvegarde locale hors dépôt contient les anciens PDF et sources LaTeX.

## Comparaison classique et quantique

Dans Audit, Méthodes étudiées présente les paramètres et les limites de la division, de Fermat, du PGCD et de l’estimation de phase. Mesures sépare le temps des vérifications arithmétiques des mesures Aer. Le laboratoire quantique montre les périodes fournies et celles estimées sur les comptages. Défi RSA propose six questions scientifiques et conserve le score de cet entraînement dans SQLite. [Résultats Sprint 11](docs/sprint_11.md) · [Limites de la recette](docs/ACCEPTANCE_REPORT.md)

## Sprint 14 — expériences de recherche

Voir le [journal technique et le parcours utilisateur](docs/sprint_14.md). La recherche classique utilise exclusivement des clés synthétiques du catalogue (16 et 24 bits) ; les autres tailles restent disponibles pour le chiffrement et les vérifications. La simulation modulaire quantique est limitée à 15 et 21. La collecte reproductible (72 observations) est indépendante des archives : `python -m scripts.run_classroom_search_benchmark`. Le Sprint 14 avait atteint 184 tests réussis et 92,09 % de couverture avec branches.

## Sprint 15 — parcours guidé et défi sur la clé sélectionnée

Le tableau de bord et les vues de génération, audit et calculs affichent les étapes réellement enregistrées pour chaque clé. La consultation historique est séparée du calcul actif. Les validations récentes mémorisent leur observation source et leur message ; le défi de décomposition corrige une proposition sur une clé de cours et conserve un score par clé. [Parcours et limites](docs/sprint_15.md).

## Livraison finale et démarrage Windows

[Correspondance avec le sujet de l'enseignant](docs/TEACHER_REQUIREMENTS.md). La version finale ajoute un challenge local à faiblesse masquée (16 bits), préserve l'entraînement et les mesures précédentes, et enrichit le notebook des durées de recherche. L'épreuve officielle reste en attente des données inédites de l'enseignant ; le rapport, la présentation et la vidéo ne sont pas livrés ici.

Depuis PowerShell, à la racine du dossier, Docker Desktop démarré :

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-RSA-X-Lab.ps1
```

Pour lancer sans Docker : ajouter `-Mode Python`. En cas de port occupé : ajouter `-Port 8502`. Le démarrage Docker vérifie les réponses HTTP et exécute un smoke test de toutes les opérations essentielles dans un répertoire temporaire du volume, sans toucher au catalogue. Le test peut aussi être exécuté directement avec `docker compose exec -T lab python -m src.runtime_smoke --http`. La construction, le démarrage et le test de fonctionnement ont été rejoués sous Docker Desktop après la correction du délai des démonstrations. [Recette Windows](docs/FINAL_VALIDATION.md)
