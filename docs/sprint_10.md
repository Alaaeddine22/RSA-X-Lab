# Sprint 10 · Laboratoire quantique et suspension académique

Branche locale `feature/quantum-cryptanalysis` créée à partir de `bc0adeb`. La référence du Sprint 9 compte 141 tests réussis, 96,02 % de couverture et 12 critères PASS pour 6 BLOCKED.

| Avant | Après |
| --- | --- |
| Sept vues Streamlit consacrées à RSA et à ses mesures. | Une huitième vue exécute deux circuits d’estimation de phase sur cycle connu, avec Qiskit et Aer sur CPU. |
| Les mesures et le catalogue portaient sur RSA et les exercices arithmétiques. | Les observations quantiques ont un historique et des exports séparés. Les 1 000 observations archivées et les 480 observations du Sprint 9 restent conservées. |
| Les PDF, les sources LaTeX et le script de préparation étaient présents dans le workspace actif. | Les PDF et fichiers LaTeX ont été retirés du dépôt actif après vérification d’une sauvegarde extérieure. Le script renvoie un état de suspension. La vue Rapports reste disponible pour les résultats expérimentaux. |

## Mesures Windows observées

Python 3.12.10, Qiskit 2.2.3 et Aer 0.17.2. Les deux exécutions utilisent 512 mesures et la graine 202610.

| Référence | Qubits | Mesures dans les cases de référence | Aer (ms) | CPU (ms) | Processus (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15, période connue 4 | 8 | 512 / 512 (100 %) | 25,24 | 15,63 | 5 703,78 |
| 21, période connue 6 | 9 | 405 / 512 (79,1 %) | 20,04 | 15,63 | 3 877,36 |

Pour le cycle de période 4, les quatre cases `000000`, `010000`, `100000` et `110000` ont respectivement reçu 116, 114, 138 et 144 tirages. Le cycle de période 6 donne des pics approchés sur la grille à six bits. Les durées illustrent deux exécutions CPU locales et incluent des périmètres différents selon la colonne. Les périodes et facteurs de référence étaient connus avant l’exécution. [Méthode, validation et limites](quantum_lab.md)

## Suspension des supports académiques

Les deux PDF et les trois sources LaTeX ont été copiés dans le dossier local voisin `RSA-X-Lab-academic-backup-bc0adeb`. La sauvegarde contient aussi le script vidéo et l’ancien script de préparation. Les sept copies ont été vérifiées par SHA-256 avant le retrait des cinq fichiers actifs. Le manifeste `SHA256SUMS.txt` accompagne la sauvegarde. Aucun support académique n’a été généré pendant le Sprint 10.

La suspension reste applicable aux prochains sprints jusqu’à autorisation explicite. Le README, les documents techniques et les résultats publics restent consultables. L’historique Git a été conservé.

## Recette scientifique

Le nouveau circuit observe les phases d’un modèle dont la période est déjà connue. La division d’essai automatisée (REC-03), Fermat automatisé (REC-04), l’extraction de facteurs par PGCD de modules publics (REC-05) et la reconstruction privée (REC-06) restent indisponibles. Le délai a été testé sur le simulateur CPU, tandis que le critère d’interruption d’attaques (REC-08) reste ouvert. Le défi inédit (REC-12) attend toujours les données de l’enseignant. [Matrice REC-01 à REC-18](ACCEPTANCE_REPORT.md)


## Validation finale

| Contrôle | Résultat |
| --- | --- |
| Pytest | 158 tests réussis, dont les 141 cas de référence. Les 17 nouveaux cas couvrent les circuits, les entrées, Aer, l’arrêt, SQLite, les exports et Streamlit. |
| Couverture | 94,83 % de couverture de src, branches comprises. Les processus enfants Aer sont testés par exécution mais leurs lignes ne sont pas instrumentées par cette commande. |
| Qualité | Ruff, vérification du formatage et pip check réussis. Le point d’entrée académique désactivé quitte avec l’état attendu sans créer de fichier. |
| Docker Compose | Configuration, construction, démarrage et état sain vérifiés en projet isolé. Les routes / et /_stcore/health ont répondu HTTP 200. |
| Edge et SQLite | Huit vues chargées. Le cas 15 a été lancé depuis la vue, et le 21 depuis le moteur du même conteneur. Les deux UUID, résultats et durées sont retrouvés après actualisation et redémarrage du conteneur. Le catalogue RSA et son message témoin sont également conservés. |
| Délai et exports | L’arrêt réel du processus a été vérifié à 1 ms. Les exports d’un échec ne renseignent aucun comptage ni aucune durée Aer. Les exports d’une réussite correspondent aux comptages observés. |

Dans le conteneur de recette, les blocs Aer ont duré 16,25 ms pour 15 et 15,61 ms pour 21. Les processus ont duré 3 045,18 et 1 992,56 ms. Les deux histogrammes ont restitué respectivement 512 et 405 tirages dans les cases de référence sur 512. Le volume temporaire a été retiré après la recette. Le volume habituel du laboratoire a été préservé.

## Captures Edge

- [Laboratoire et circuit](images/sprint10-quantique.png)
- [Histogramme et durée observée](images/sprint10-histogramme.png)
- [Comparaison des deux simulations](images/sprint10-mesures.png)

## Fichiers modifiés

- Application · [navigation](../app/Home.py), [vue quantique](../app/pages/07_Quantum_Lab.py), [présentation des résultats](../app/components/quantum_results.py), [Mesures](../app/pages/04_Benchmark.py), [Rapports](../app/pages/06_Reports.py).
- Moteur · [paquet quantique](../src/quantum/), [catalogue SQLite](../src/lab_store.py), [dépendances](../requirements.txt), [tests du moteur](../tests/test_quantum.py) et [tests d’interface](../tests/test_quantum_ui.py).
- Documentation · [README](../README.md), [statut](PROJECT_STATUS.md), [architecture](architecture.md), [matrice de recette](ACCEPTANCE_REPORT.md), [Sprint 8](sprint_8.md), [Sprint 9](sprint_9.md), [guide quantique](quantum_lab.md), ce journal et les trois captures.
- Suspension · [point d’entrée académique désactivé](../scripts/prepare_report.py). Les fichiers main.pdf, main.tex, presentation.pdf, presentation.tex et results.tex du dossier docs/report ont été archivés hors dépôt et retirés.
