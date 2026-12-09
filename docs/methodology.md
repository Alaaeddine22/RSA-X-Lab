# Méthodologie expérimentale

## Plan expérimental

Les tailles pédagogiques sont 16, 24, 32, 40, 48 et 64 bits. Pour chaque taille et scénario, le protocole crée dix lots avec une graine de 314159. Un lot contient une clé, ou deux pour le scénario de partage. La distance correspond à la première paire du lot. La référence RSA-OAEP génère dix clés de 2048 bits avec l’aléa de la bibliothèque.

Les opérations observées sont la génération, le contrôle des facteurs déjà détenus et le chiffrement suivi du déchiffrement. Sur un lot de deux clés, l’audit examine les deux et l’aller-retour concerne la première. La référence comprend la génération et l’aller-retour OAEP. Le message du benchmark est identique dans toutes les conditions.

## Collecte et statistiques

- Le chronomètre est `perf_counter_ns()`. La production des exports et le calcul des statistiques se font après les mesures.
- Le budget nominal est de 250 ms par opération. Un dépassement est constaté à la fin de la mesure. Le champ historique `timeout` traduit ce dépassement. La génération des petites clés s’arrête après 512 essais de candidats si elle échoue.
- Une génération sans clé produit sa propre observation d’échec, puis les étapes dépendantes sont omises. Le taux de réussite porte sur les observations enregistrées.
- Le percentile 95 est l’observation de rang supérieur `ceil(0,95 × n)`. L’écart-type d’échantillon est calculé pour au moins deux valeurs.
- Le JSON préserve le type des valeurs. Le CSV conserve la cellule distance vide pour la référence et la cellule motif vide en cas de succès.

## Interprétation

La [configuration machine et logicielle](../data/results/metadata.json) accompagne chaque collecte. La graine reproduit les clés pédagogiques et leurs distances. Les durées et les clés OAEP varient entre exécutions. Les durées reflètent aussi l’ordonnancement du système et les versions des bibliothèques. Le scénario de partage fait plus de travail lors de la génération et de l’audit. La référence OAEP appelle une autre implémentation et ajoute un remplissage. Les observations portent sur les opérations du laboratoire, indépendamment du coût d’une cryptanalyse.
