# RSA-X-Lab

**Advanced RSA Cryptanalysis & Weak Key Analysis**

*Break the weakness, not the algorithm.*

Laboratoire francophone consacré à la génération RSA, aux anomalies des clés synthétiques et à la mesure expérimentale. L’application présente sept vues, du générateur aux rapports. La méthodologie décrit les opérations et les unités de mesure.

Alaaeddine Khassali · Reda Chouikh · Mohamed Wadi

## Démarrer sous PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/Home.py
```

Ouvrir [RSA-X-Lab](http://localhost:8501).

## Démarrer avec Docker

```powershell
docker compose config
docker compose up --build -d
docker compose ps
```

Les ports sont publiés sur la boucle locale. La variable `RSA_X_LAB_PORT` permet de changer le port hôte Compose.

## Reproduire l’expérience

Depuis la racine, utiliser [la méthodologie](docs/methodology.md) et [le notebook](notebooks/experimental_analysis.ipynb).

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m scripts.generate_dataset --seed 314159
.\.venv\Scripts\python.exe -m scripts.run_benchmark --trials 10 --seed 314159 --budget-ms 250 --output .venv/reproduction
.\.venv\Scripts\python.exe -m scripts.prepare_report
.\.venv\Scripts\python.exe -m scripts.validate_project
```

## Livrables

- [Guide utilisateur](docs/user_guide.md), [architecture](docs/architecture.md), [contrats](docs/interface_contract.md) et [limites de sécurité](docs/security.md).
- [Observations](data/results/benchmark.csv), [statistiques](data/results/summary.csv) et [métadonnées](data/results/metadata.json).
- [Rapport LaTeX](docs/report/main.tex), [présentation Beamer](docs/report/presentation.tex) et [script de démonstration](docs/demo_video.md).
- [État du projet et preuves de recette](docs/PROJECT_STATUS.md).

Le Sprint 5 vérifie des exemples fixes de division, de Fermat et de PGCD, ainsi qu’un vecteur RSA aux paramètres connus. Les mesures distinguent la génération, l’audit des paramètres, le chiffrement, le déchiffrement et l’aller-retour. Le budget est évalué après chaque opération. La factorisation automatisée, la récupération de clés à partir de paramètres publics et le défi de récupération restent bloqués. Le défi de chiffrement modulaire est disponible. [Recette du Sprint 5](docs/sprint_5.md)

## Sprint 6

L’interface exécute six scénarios arithmétiques sur des opérandes publiés et propose quatre questions corrigées. Les 940 lignes historiques sont préservées. Les nouvelles mesures arithmétiques sont accessibles séparément. Le délai du processus arrête les calculs disponibles et le plafond limite les étapes.

```powershell
.\.venv\Scripts\python.exe -m scripts.run_demonstrations --trials 10 --deadline-ms 3000 --iteration-limit 16
.\.venv\Scripts\python.exe -m scripts.run_benchmark --deadline-ms 30000 --output .venv/reproduction
```

[L’audit final](docs/FINAL_AUDIT.md) et [la recette des 18 critères](docs/ACCEPTANCE_REPORT.md) détaillent les preuves et les objectifs ouverts.
