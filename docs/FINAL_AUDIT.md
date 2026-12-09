# Audit final du laboratoire

## Périmètre vérifié

La branche du Sprint 6 est issue du commit `9f4a471` du Sprint 5. Le lot historique de 940 lignes, ses statistiques et ses métadonnées sont conservés. [Méthodologie](methodology.md)

Le catalogue propose les divisions avec candidats annoncés, les identités de Fermat pour deux paires de facteurs données, les étapes d’Euclide sur deux paires publiées et la vérification du vecteur RSA. Le sélecteur transmet seulement l’identifiant d’un exemple. Les réponses des exercices sont comparées localement à la réponse du catalogue et n’alimentent aucune recherche de facteurs.

## Exécution expérimentale

Le banc des démonstrations impose un délai configurable au processus enfant et vérifie le plafond avant chaque étape suivante. Un délai atteint provoque l’arrêt et la récupération du processus. Un plafond d’étapes rend la trace déjà produite. Les erreurs de démarrage, de calcul et de format du résultat sont signalées. Un arrêt temporel laisse les colonnes de durée de calcul et de nombre d’étapes vides lorsque le processus n’a pas renvoyé sa trace. [Supervision](../src/execution.py) · [Tests de limites](../tests/test_lessons.py)

Le bench RSA permet aussi de superviser l’ensemble du lot en CLI. Le sous-processus écrit dans un répertoire temporaire. Seul un lot terminé est publié. Le champ historique `timeout` se rapporte au budget mesuré après chaque opération. [Script](../scripts/run_benchmark.py) · [Test de conservation des exports](../tests/test_demo_benchmark.py)

## Exigences ouvertes

La division d’essai automatisée, Fermat automatisé, l’extraction de facteurs à partir d’un lot de modules publics et la reconstruction privée demeurent bloqués. Une telle automatisation permettrait d’extraire des paramètres privés à partir de données publiques. Le catalogue fixe est limité aux opérandes publiés. Le critère d’arrêt strict des expériences de cryptanalyse demeure bloqué malgré l’arrêt vérifié pour les opérations disponibles. Le défi initial de récupération dépend de cette capacité et reste indisponible. [Recette](ACCEPTANCE_REPORT.md) · [Sécurité](security.md)

Les vérifications locales utilisent Windows, l’environnement virtuel du projet et Docker Compose. Les écritures et actions Git ou Docker ont été exécutées avec les autorisations nécessaires. La CI distante attend une publication. La soutenance peut démontrer les étapes, le score, une trace interrompue et la distinction entre les deux chronomètres.
