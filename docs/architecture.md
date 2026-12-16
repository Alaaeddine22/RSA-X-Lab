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

## Catalogue persistant et comparaison des scénarios

Le point d’entrée Streamlit charge les huit vues. Cinq vues partagent la sélection dans SQLite. Le catalogue utilise l’UUID de la clé et l’identifiant de l’observation, puis lit les données protégées du message ou du calcul lié. Les observations anciennes sans lien explicite conservent leur résultat historique. Compose monte le volume lab-data dans /lab/runtime et expose l’application sur la boucle locale.

Le comparatif de proximité est produit en CLI par le même moteur que le benchmark historique. Il écrit CSV, JSON, médianes par groupe et métadonnées dans un dossier distinct. Mesures, Rapports et le notebook relisent ce même jeu. Les distances de la collecte autonome ne sont pas associées aux modules du catalogue. [Méthodologie](methodology.md) · [Données](../data/results/sprint_9_spacing/metadata.json)

## Simulateur quantique local

Les modèles, les circuits et les métriques sont dans src/quantum. Un processus enfant exécute Aer sous le délai du superviseur commun. SQLite ajoute la table quantum_experiments au catalogue v1 et garde les données quantiques séparées des clés et messages RSA. Les vues Laboratoire quantique, Mesures et Rapports relisent cette table. [Guide et protocole](quantum_lab.md)
