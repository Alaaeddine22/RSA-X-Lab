# Méthodologie expérimentale

## Plan expérimental

Les tailles pédagogiques sont 16, 24, 32, 40, 48 et 64 bits. Pour chaque taille et scénario, le protocole crée dix lots avec une graine de 314159. Un lot contient une clé, ou deux pour le scénario de partage. La distance correspond à la première paire du lot. La référence RSA-OAEP génère dix clés de 2048 bits avec l’aléa de la bibliothèque.

| Opération | Intervalle mesuré et contrôle |
| --- | --- |
| `KEY_GENERATION` | Génération des clés du lot. |
| `LOCAL_AUDIT` | Audit de toutes les clés pédagogiques du lot avec leurs facteurs déjà connus. |
| `ENCRYPTION` | Encodage et chiffrement du message de référence avec la première clé du lot. |
| `DECRYPTION` | Déchiffrement et décodage du résultat de l’étape précédente. |
| `ROUND_TRIP` | Intervalle complet qui recouvre les deux phases du même essai. |

Le chemin RSA-OAEP est mesuré pour la référence. L’audit des paramètres n’est applicable qu’aux lots pédagogiques. Le résultat du déchiffrement est comparé au message de référence. Cette vérification commune qualifie les deux phases et l’aller-retour. Une même paire de phases mesurée produit trois lignes corrélées.

## Collecte et statistiques

- Le chronomètre est `perf_counter_ns()`. En mode détaillé, trois lectures ordonnées bornent le chiffrement, le déchiffrement et l’aller-retour. L’égalité du texte, l’export et les statistiques sont calculés hors de ces intervalles.
- Le budget nominal est de 250 ms, appliqué à chaque intervalle après son exécution. Le champ historique `timeout` marque un dépassement observé. Un délai d’interruption agirait pendant l’exécution et pourrait empêcher le retour d’un résultat. Les fichiers historiques ne mesurent aucun arrêt temporel. En Sprint 6, l’option CLI de supervision s’applique à la durée du lot complet. La génération pédagogique dispose d’un plafond distinct de 512 essais de candidats.
- Une génération sans clé produit sa propre ligne d’échec. Les étapes dépendantes sont omises. Une opération terminée hors budget conserve son temps constaté.
- Le percentile 95 correspond à l’observation de rang `ceil(0,95 × n)`. L’écart-type d’échantillon utilise au moins deux valeurs.
- La CLI publie le détail depuis le Sprint 5. L’appel Python `run_benchmark(config)` conserve les trois types de lignes historiques. L’option `split_crypto=True` ajoute les deux phases à l’aller-retour. Les anciens résultats qui contiennent seulement l’aller-retour restent lisibles.

## Interprétation

La [configuration machine et logicielle](../data/results/metadata.json) accompagne chaque collecte. La graine reproduit les clés pédagogiques et leurs distances. Les durées et les clés OAEP varient entre exécutions. Le scénario de partage fait plus de travail lors de la génération et de l’audit. La référence OAEP appelle une autre implémentation et ajoute un remplissage. Le découpage UTF-8 des petites clés dépend de la taille du module.

Le Sprint 5 publie 940 lignes provenant de 190 lots et 94 groupes scénario–opération–taille. Les démonstrations fixes de division, de Fermat et de PGCD sont vérifiées séparément et sans chronométrage. Le nombre d’expériences de cryptanalyse exécutées vaut zéro. Les temps et les taux de validation portent sur les opérations décrites dans le tableau.

## Collecte du Sprint 6

Le lot arithmétique contient dix exécutions par scénario fixe, soit 60 lignes, dans `demonstrations.csv` et `demonstrations.json`. Le [fichier de collecte](../data/results/demonstrations_metadata.json) conserve le matériel, Python, l’horodatage et les paramètres. Les fichiers historiques restent intacts.

- `elapsed_ns` chronomètre le travail du moteur de traces avec `perf_counter_ns()`. La vérification RSA comprend le chargement conditionnel de ses modules et la lecture du vecteur. La durée n’est pas comparable à celle d’une primitive RSA isolée.
- `wall_ns` mesure l’ensemble du lancement et de la supervision. Le démarrage du processus, ses chargements et sa fermeture y figurent.
- Une étape correspond à une division pour les traces euclidiennes, à un jalon dans une identité de Fermat ou à une vérification dans le vecteur RSA. La distance est disponible pour les cas où une paire p, q est donnée.
- Le délai de 3 000 ms et le plafond de 16 étapes sont appliqués lors de la collecte publiée. Une expiration temporelle arrête le processus. En l’absence de trace, le temps du calcul et le nombre d’étapes restent vides. Une interruption par itérations conserve les étapes faites.
- Les médianes comparent des vérifications de vecteurs. Le nombre d’expériences de cryptanalyse demeure zéro.

## Observation courante et archives

Le catalogue mesure l’opération au compteur monotone local. Les valeurs observées sont consignées en nanosecondes. Les préréglages supervisés du catalogue consignent le temps du processus. Le jeu historique des démonstrations donne séparément `elapsed_ns` pour le calcul et `wall_ns` pour le processus. Comparez des opérations de même périmètre et notez le nombre d’observations effectivement tracées.

Le graphique historique de proximité utilise les distances connues à la génération. Les tailles, les scénarios et les opérations peuvent varier ensemble. Cette série décrit une association et ne mesure aucun coût de factorisation. La série des démonstrations fixes garde les traces et les plafonds. Le nombre d’étapes du catalogue est renseigné lorsque le calcul a produit une trace.

Les états explicites sont Réussi, Échoué et Interrompu. Un plafond de divisions ou un délai de processus atteint peut produire Interrompu. Les anciens enregistrements restent Non classé lorsque l’état n’avait pas été enregistré. Un dépassement de budget mesuré après l’opération historique RSA ne constitue pas une interruption.

## Comparaison des écarts entre premiers · Sprint 9

L’option --compare-spacing exécute le même moteur sur deux scénarios à chacune des tailles 16, 24, 32, 40, 48 et 64 bits. Un module proche satisfait |p − q| ≤ 32 et un module éloigné satisfait |p − q| > 32. Ce seuil sert aux scénarios pédagogiques. La référence OAEP et le scénario de partage restent hors de cette comparaison ciblée.

La collecte consignée utilise la graine 9019 et huit essais par combinaison, soit 96 lots et 480 observations. Génération, audit, chiffrement, déchiffrement et aller-retour sont distingués. L’audit s’appuie sur les facteurs détenus. Les durées individuelles sont en nanosecondes dans les exports. Le budget de 250 ms est évalué après chaque opération et le délai de 30 s supervise le processus du lot.

Les répétitions suivent le même protocole mais les scénarios sélectionnent les premiers différemment. Le coût de sélection, les valeurs des premiers et la charge de la machine influencent le chronométrage. Les phases et l’aller-retour d’un même lot sont corrélés. La collecte n’isole pas un effet causal de la seule distance et n’estime aucune durée d’attaque. [Protocole](../data/results/sprint_9_spacing/metadata.json) · [Résumé par taille](../data/results/sprint_9_spacing/summary.csv)

## Verdicts et supervision · Sprint 13

L’état d’exécution décrit la fin du calcul, l’interruption ou l’erreur. Les contrôles mathématiques indiquent séparément la validité du calcul, la liste des diviseurs confirmés, le produit des facteurs proposés, leur primalité et l’éventuelle absence de facteur commun. Un produit correct peut contenir un facteur composite. Un PGCD égal à 1 est un résultat correct sur des entiers premiers entre eux. Les témoins saisis et les facteurs connus servent à la vérification arithmétique. Pour une clé RSA connue, le contrôle de l’inversion utilise l’exposant fourni ou détenu par le catalogue.

Une interruption par plafond peut conserver les étapes déjà produites. Une expiration temporelle ne fournit aucun verdict définitif. Sous Windows, un relais attend son rattachement à un Job Object avant de lancer le calcul. La fermeture du Job Object termine son arbre, et un échec d’association empêche le lancement du calcul. Sous Linux, le superviseur arrête le groupe de processus à la sortie ou au délai. Compose active init qui récupère les descendants orphelins terminés. Un processus qui quitte délibérément le groupe sous Linux échappe à cette garantie. Le mécanisme encadre des commandes locales de confiance.

Le délai couvre l’attente de la commande et de ses flux après le lancement et le rattachement. La durée mesurée inclut aussi le démarrage, le confinement et le nettoyage. Les transactions SQLite non validées reviennent à l’état commité lors d’un arrêt. Des écritures déjà validées restent acquises. Les tests arrêtent un descendant réel et rouvrent une base ayant subi une interruption de transaction. Le test existant préserve l’export précédent lorsqu’un délai survient avant la publication. REC-08 reste ouvert pour la charge de cryptanalyse définie par la recette. [Tests de processus](../tests/test_process_tree.py) · [Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) · [Python subprocess](https://docs.python.org/3.12/library/subprocess.html)
