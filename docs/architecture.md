# Architecture

L’application Streamlit présente les vues en français. Le moteur Python indépendant gère les scénarios synthétiques, la validation des clés à la génération et la mesure des opérations. Les scripts produisent des résultats publics que lisent l’interface et le notebook.

| Couche | Responsabilité |
| --- | --- |
| `src/rsa/` | Génération, chiffrement, déchiffrement, contrôle local |
| `src/benchmark/` | Chronométrage, statistiques et jeux de paramètres |
| `src/challenge/` | Exercice de calcul à partir d’un message et d’une clé publique |
| `src/reporting/` | CSV, JSON et résultats publics |
| `app/` | Navigation et état de session |
| `scripts/` | Reproduction et validation en ligne de commande |

Le contrôle local utilise uniquement les facteurs déjà détenus par le générateur. Le centre d’analyse est une vue défensive. Les démonstrations de cours exécutent des calculs sur les valeurs publiées du catalogue. Les contrats `AuditResult` et `Operation` reflètent ce périmètre.

## Exécution supervisée

La vue Audit sélectionne un identifiant du catalogue dans `src/lessons.py`. `src/lab.py` déclenche un processus dédié qui calcule une trace et la restitue en JSON. `src/execution.py` applique le délai. La trace conserve uniquement les étapes effectivement exécutées. Le défi utilise les mêmes identifiants pour associer chaque correction à un exercice connu.

Le jeu historique et le jeu arithmétique sont chargés séparément. Le tableau de bord lit aussi les indicateurs établis à partir des sorties de Pytest et du rapport de recette.
