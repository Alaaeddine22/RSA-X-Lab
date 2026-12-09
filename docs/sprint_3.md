# Sprint 3 — Benchmarks et interface

La collecte exécutée sous Windows a produit 560 observations dans 56 groupes, avec 10 répétitions, une graine de 314159 et un budget de 250 ms. Les 560 observations ont été validées dans ce budget. Les [métadonnées](../data/results/metadata.json) et les [statistiques](../data/results/summary.csv) proviennent de la collecte.

Sept vues Streamlit relient la génération, l’audit, les calculs de session, les filtres, le défi et les exports. Deux tests d’intégration ont parcouru les sept vues et vérifié le chiffrement, l’audit et la validation d’une réponse. Le défi porte sur le calcul de chiffrement avec une clé publique et un message entier.
