# RSA-X-Lab

**Break the weakness, not the algorithm.**

[![Validation GitHub Actions](https://github.com/Alaaeddine22/RSA-X-Lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Alaaeddine22/RSA-X-Lab/actions/workflows/ci.yml)
[![Version Git](https://img.shields.io/github/v/tag/Alaaeddine22/RSA-X-Lab?label=version)](https://github.com/Alaaeddine22/RSA-X-Lab/tags)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

Laboratoire francophone de cryptographie appliquée. RSA-X-Lab montre comment la taille du module, la proximité des facteurs et la réutilisation d’un nombre premier affectent des clés synthétiques. Il permet de générer les clés, vérifier les relations RSA, mesurer les opérations reproductibles et étudier leurs limites.

**v0.9.0 est une version intermédiaire fonctionnelle.** La recette compte 12 critères validés et 6 exigences scientifiques bloquées. [Notes de version](docs/RELEASE_NOTES.md) · [Recette détaillée](docs/ACCEPTANCE_REPORT.md)

## Aperçu

![Vue d’ensemble de RSA-X-Lab avec les indicateurs de recette](docs/images/tableau-de-bord.png)

![Sélection et exécution d’un exemple fixe dans la vue Audit des clés](docs/images/demonstration.png)

## Fonctionnalités

| Vue | Fonction |
| --- | --- |
| Vue d’ensemble | Indicateurs tirés des observations et de la dernière recette locale. |
| Générateur RSA | Clés synthétiques de 16 à 64 bits, référence OAEP de 2048 bits, chiffrement et déchiffrement UTF-8. |
| Audit des clés | Contrôle des facteurs détenus et six démonstrations sur des opérandes publiés. |
| Calculs RSA | Vérification des relations mathématiques et du vecteur de cours. |
| Mesures | Filtres par opération, scénario et taille, graphiques et exports CSV et JSON. |
| Défi RSA | Exercice de chiffrement entier et quatre questions corrigées, avec score de session. |
| Rapports | Accès aux mesures, aux métadonnées et aux recommandations. |

## Architecture et technologies

- `src/rsa/`, `src/lessons.py` et `src/execution.py` gèrent la génération, les calculs sur vecteurs fixes et la supervision des processus. Python 3.12, SymPy et Cryptography assurent les opérations métier.
- `app/` présente les sept vues avec Streamlit, Pandas et Plotly. Les scripts publient des données CSV et JSON que l’application et le notebook peuvent lire.
- Pytest, pytest-cov, Ruff et GitHub Actions contrôlent le projet. Docker Compose installe et exécute le service local. [Architecture](docs/architecture.md) · [Contrats](docs/interface_contract.md)

## Installation et démarrage

### Docker

```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
```

Le service est accessible sur [localhost:8501](http://localhost:8501). Le port hôte peut être changé avec `RSA_X_LAB_PORT`.

### Python sous PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/Home.py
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

La recette locale de v0.9.0 a exécuté **87 tests avec succès**, atteint **95,45 % de couverture** du moteur et confirmé les sept vues et la route de santé Docker. Le badge GitHub Actions reflète l’état du workflow distant. [Audit](docs/FINAL_AUDIT.md)

## Résultats expérimentaux

Le dépôt contient **1 000 observations**. Le lot de 940 lignes couvre la génération, l’audit, le chiffrement, le déchiffrement et l’aller-retour. Les 60 lignes supplémentaires couvrent des démonstrations mathématiques exécutées sur un catalogue fixe. Ces deux jeux correspondent à 190 lots RSA et 60 exécutions pédagogiques. [Mesures RSA](data/results/benchmark.csv) · [Démonstrations](data/results/demonstrations.csv) · [Méthodologie](docs/methodology.md) · [Notebook](notebooks/experimental_analysis.ipynb)

```powershell
.\.venv\Scripts\python.exe -m scripts.run_benchmark --trials 10 --seed 314159 --budget-ms 250 --deadline-ms 30000 --output .venv/reproduction
.\.venv\Scripts\python.exe -m scripts.run_demonstrations --trials 10 --deadline-ms 3000 --iteration-limit 16 --output .venv/reproduction
```

## Limites et suite du travail

Les six exigences ouvertes couvrent la factorisation automatisée par division d’essai ou Fermat, l’analyse PGCD de lots de modules publics, la reconstruction de clés privées, l’arrêt des expériences de cryptanalyse et le défi de récupération. Les mesures publiées comportent **zéro expérience de cryptanalyse**. La supervision est validée sur les démonstrations et sur le lot RSA facultatif. [État du projet](docs/PROJECT_STATUS.md) · [Sécurité](docs/security.md)

La feuille de route prévoit de consolider la reproductibilité sur plusieurs machines, de suivre la CI et de maintenir un relevé explicite des exigences ouvertes.

## Équipe et licence

Alaaeddine Khassali · Reda Chouikh · Mohamed Wadi

Code source distribué sous licence MIT. [Texte de la licence](LICENSE)
