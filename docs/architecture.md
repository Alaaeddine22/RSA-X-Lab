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

Le contrôle local utilise uniquement les facteurs déjà détenus par le générateur. Le centre d’analyse est une vue défensive. Les exemples de cryptanalyse sont documentaires. Les contrats `AuditResult` et `Operation` reflètent ce périmètre.
