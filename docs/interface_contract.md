# Contrats d’interface

- `RSAPublicKey` contient le module et l’exposant public. L’export encode le module en chaîne décimale pour conserver la précision dans les lecteurs JSON.
- `RSAKeyPair` associe une clé publique aux facteurs et à l’exposant privés qui restent en mémoire.
- `AuditResult` contient des indicateurs de validité, taille, proximité et réutilisation de facteurs. Les facteurs restent hors du résultat.
- `ExperimentConfig` décrit la graine, les répétitions, le budget de mesure et la présence de la référence.
- `BenchmarkResult` conserve l’opération, la taille, le temps en nanosecondes et, le cas échéant, la raison de l’échec. La distance est omise pour la référence. `timeout` indique un dépassement constaté après exécution. `ENCRYPTION` et `DECRYPTION` sont les phases d’un même `ROUND_TRIP`. Les trois observations partagent l’identifiant de lot.
- `Challenge` présente une clé publique avec un message entier. La réponse attendue est une donnée de session.

- `LessonTrace` relie les étapes exécutées, leur durée, le statut et la vérification du vecteur. `DemoResult` ajoute la durée du processus supervisé et une erreur éventuelle. Le statut est `COMPLETED`, `ITERATION_LIMIT`, `DEADLINE` ou `ERROR`. Une expiration peut laisser la trace absente.
- `DemoObservation` conserve opération, scénario, bits, distance éventuelle, étape, statut et les deux durées. Ce format est distinct de `BenchmarkResult`.

## Navigation et export du catalogue · Sprint 8

| Contrat | Comportement |
| --- | --- |
| Clé active | L’UUID est conservé dans SQLite sur ce poste. Les cinq vues du catalogue utilisent la même sélection. |
| Observation active | L’identifiant numérique est stable. Une clé accepte ses propres observations et la génération de son lot. « Toutes les opérations de cette clé » réaffiche le contexte courant. |
| Observations archivées | Une observation de message restitue le chiffré lié. Les résultats protégés d’audit ou de relations sont restitués pour leur observation. Les anciens relevés dépourvus de liens sont affichés sans résultat associé. |
| CSV et JSON | L’export est limité à la sélection ou au lot. Modulus décimal sous forme de chaîne dans JSON pour conserver les 64 bits et la référence OAEP. Durée en ns, état, étapes disponibles et méthode. |
| Exercices | L’atelier indépendant conserve ses opérandes séparés. Le parcours à trois niveaux enregistre uniquement le niveau, le résultat, les indices utilisés et la date UTC. |
