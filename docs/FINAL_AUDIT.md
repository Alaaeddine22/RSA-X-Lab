# Audit final du laboratoire

**Livraison finale.** La recette Windows de référence a validé 192 tests avec 94,43 % de couverture avec branches, Docker Desktop et les huit vues dans Edge. La matrice compte 16 critères validés. Le défi officiel et le rapport académique suspendu restent ouverts. Les bilans suivants retracent les jalons précédents. [Validation Windows](FINAL_VALIDATION.md) · [Exigences de l’enseignant](TEACHER_REQUIREMENTS.md).

**Sprint 15 :** le parcours guidé est lié à la clé et la validation à la recherche et au message. Le défi de décomposition est un entraînement local ; la recette officielle demeure en attente. [Journal technique](sprint_15.md).

**Mise à jour Sprint 14.** Le bilan courant et les contrôles réels sont dans [sprint_14.md](sprint_14.md) et la [matrice de recette](ACCEPTANCE_REPORT.md). Les paragraphes suivants sont des jalons historiques, non des affirmations sur la version courante.

## Recette classique et quantique du Sprint 11

Les observations disponibles couvrent 10 vérifications de division, 20 identités de Fermat et 20 calculs de PGCD sur des paires de cours archivées. Le simulateur local a donné les périodes estimées 4 et 6 sur les deux circuits aux périodes déjà fournies. Les sources et périmètres des chronométrages restent distincts.

La recette a contrôlé le produit, le totient, l’inversion et le déchiffrement avec les paramètres détenus. Le plafond d’étapes conserve une trace partielle et le délai peut interrompre le processus. Le défi inédit reste en attente des données de l’enseignant. Les critères REC-03, 04, 05, 06, 08 et 12 restent BLOCKED. [Preuves et limites](sprint_11.md) · [Matrice](ACCEPTANCE_REPORT.md)

## Recette académique du Sprint 9

Le cahier des charges du sujet 4 fixe les objectifs de génération et d’explication de RSA, de factorisation contrôlée, de reconstruction privée, de comparaison des méthodes, de détection de facteur partagé, de mesure des attaques et de défi inédit. Le prototype valide la génération, l’audit des facteurs détenus, les allers-retours avec une clé connue, les exercices et le protocole de mesure des opérations disponibles.

Le scénario « Premiers éloignés » complète les scénarios de génération. La comparaison contrôlée du Sprint 9 utilise 96 clés synthétiques et 480 observations d’opérations réalisées, sous une graine publiée. Les archives conservent leurs 940 opérations RSA et leurs 60 démonstrations supervisées. Les mesures d’attaque restent indisponibles.

La vérification du délai réel concerne le processus enfant de démonstration ou de collecte. Le plafond d’étapes conserve la trace partielle. Un budget dépassé après exécution reste un constat, distinct de l’interruption. Le test de non-régression vérifie qu’une collecte arrêtée préserve l’export précédent.

Les critères REC-03, REC-04, REC-05 et REC-06 restent ouverts car la factorisation automatique, la recherche de facteurs communs sur des modules publics et la reconstruction privée ne sont pas exécutées. REC-08 reste ouvert pour l’interruption d’attaques. REC-12 dépend de la récupération et du jeu inédit de l’enseignant, actuellement absent. [Recette des 18 critères](ACCEPTANCE_REPORT.md) · [État du défi](final_challenge.md) · [Journal et preuves Sprint 9](sprint_9.md)

## Historique des recettes

## Périmètre vérifié

La branche du Sprint 6 est issue du commit `9f4a471` du Sprint 5. Le lot historique de 940 lignes, ses statistiques et ses métadonnées sont conservés. [Méthodologie](methodology.md)

Le catalogue propose les divisions avec candidats annoncés, les identités de Fermat pour deux paires de facteurs données, les étapes d’Euclide sur deux paires publiées et la vérification du vecteur RSA. Le sélecteur transmet seulement l’identifiant d’un exemple. Les réponses des exercices sont comparées localement à la réponse du catalogue et n’alimentent aucune recherche de facteurs.

## Exécution expérimentale

Le banc des démonstrations impose un délai configurable au processus enfant et vérifie le plafond avant chaque étape suivante. Un délai atteint provoque l’arrêt et la récupération du processus. Un plafond d’étapes rend la trace déjà produite. Les erreurs de démarrage, de calcul et de format du résultat sont signalées. Un arrêt temporel laisse les colonnes de durée de calcul et de nombre d’étapes vides lorsque le processus n’a pas renvoyé sa trace. [Supervision](../src/execution.py) · [Tests de limites](../tests/test_lessons.py)

Le bench RSA permet aussi de superviser l’ensemble du lot en CLI. Le sous-processus écrit dans un répertoire temporaire. Seul un lot terminé est publié. Le champ historique `timeout` se rapporte au budget mesuré après chaque opération. [Script](../scripts/run_benchmark.py) · [Test de conservation des exports](../tests/test_demo_benchmark.py)

## Exigences ouvertes

La division d’essai automatisée, Fermat automatisé, l’extraction de facteurs à partir d’un lot de modules publics et la reconstruction privée demeurent bloqués. Une telle automatisation permettrait d’extraire des paramètres privés à partir de données publiques. Le catalogue fixe est limité aux opérandes publiés. Le critère d’arrêt strict des expériences de cryptanalyse demeure bloqué malgré l’arrêt vérifié pour les opérations disponibles. Le défi initial de récupération dépend de cette capacité et reste indisponible. [Recette](ACCEPTANCE_REPORT.md) · [Sécurité](security.md)

Les vérifications locales utilisent Windows, l’environnement virtuel du projet et Docker Compose. Les écritures et actions Git ou Docker ont été exécutées avec les autorisations nécessaires. Le workflow distant est consultable dans GitHub Actions. La soutenance peut démontrer les étapes, le score, une trace interrompue et la distinction entre les deux chronomètres.

## Audit préalable à v0.9.0

La recette a reproduit les 87 tests et la couverture de 95,45 %. Docker a servi les sept vues et renvoyé HTTP 200 pour la racine et la route de santé. Les exports contiennent 940 mesures RSA et 60 traces arithmétiques. La branche historique RSA Core passe ses 29 tests avec 89,24 % de couverture, sous le seuil de 90 %. Pour la publication, sa référence avance jusqu’au premier descendant validant l’audit, avec 31 tests et 96,02 % de couverture. Les commits du jalon initial restent dans son historique.

Les supports académiques et leurs anciennes versions sont conservés dans le workspace. L’historique public écarte leur contenu et utilise une adresse d’auteur de confidentialité GitHub.
