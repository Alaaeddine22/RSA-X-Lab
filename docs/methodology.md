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
- Le budget nominal est de 250 ms, appliqué à chaque intervalle après son exécution. Le champ historique `timeout` marque un dépassement observé. Un délai d’interruption agirait pendant l’exécution et pourrait empêcher le retour d’un résultat. Ce mécanisme est absent du benchmark. La génération pédagogique dispose d’un plafond distinct de 512 essais de candidats.
- Une génération sans clé produit sa propre ligne d’échec. Les étapes dépendantes sont omises. Une opération terminée hors budget conserve son temps constaté.
- Le percentile 95 correspond à l’observation de rang `ceil(0,95 × n)`. L’écart-type d’échantillon utilise au moins deux valeurs.
- La CLI publie le détail depuis le Sprint 5. L’appel Python `run_benchmark(config)` conserve les trois types de lignes historiques. L’option `split_crypto=True` ajoute les deux phases à l’aller-retour. Les anciens résultats qui contiennent seulement l’aller-retour restent lisibles.

## Interprétation

La [configuration machine et logicielle](../data/results/metadata.json) accompagne chaque collecte. La graine reproduit les clés pédagogiques et leurs distances. Les durées et les clés OAEP varient entre exécutions. Le scénario de partage fait plus de travail lors de la génération et de l’audit. La référence OAEP appelle une autre implémentation et ajoute un remplissage. Le découpage UTF-8 des petites clés dépend de la taille du module.

Le Sprint 5 publie 940 lignes provenant de 190 lots et 94 groupes scénario–opération–taille. Les démonstrations fixes de division, de Fermat et de PGCD sont vérifiées séparément et sans chronométrage. Le nombre d’expériences de cryptanalyse exécutées vaut zéro. Les temps et les taux de validation portent sur les opérations décrites dans le tableau.
