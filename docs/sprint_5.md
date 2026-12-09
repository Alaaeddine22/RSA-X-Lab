# Sprint 5 — Complétude fonctionnelle et validation scientifique

## État vérifié

| Mesure de recette | Avant, sur `d76addb` | Après, sur `feature/scientific-completion` |
| --- | --- | --- |
| Pytest | 42 réussis, 0 échec | 50 réussis, 0 échec |
| Couverture de `src`, branches comprises | 95,89 % | 96,31 % |
| Mesures publiées | 560, trois opérations et 56 groupes | 940, cinq opérations et 94 groupes |
| Docker | Conteneur existant sain, HTTP 200 sur la route de santé | Image reconstruite, conteneur sain. HTTP 200 sur `/` et `/_stcore/health`. |
| Vues Streamlit | Sept vues et exemples annotés | Sept vues avec périmètre indiqué, calculs fixes vérifiés et filtres par phase |

Les tests existants ont été conservés. Les commandes Pytest en mode détaillé et avec couverture des branches ont chacune exécuté les 50 tests. Les deux contrôles Ruff et `pip check` ont réussi. Docker Compose a validé la configuration, construit et démarré l’image. Le conteneur a validé le vecteur RSA et chargé les 940 lignes du jeu publié. Les quatre cellules de code du notebook ont été exécutées. Les deux PDF ont été recompilés et comptent cinq et douze pages. Tectonic a signalé l’absence de configuration Fontconfig sur Windows avec un code de sortie nul.

## Causes des blocages

| Critère | Cause observée et nature du blocage |
| --- | --- |
| REC-03 | La page initiale décrivait la division d’essai et le moteur ne contenait aucun parcours de recherche. Le nouveau calcul vérifie trois divisions annoncées. Le critère initial exige une factorisation automatisée, exclue par la limite de sécurité. |
| REC-04 | L’identité de Fermat était affichée sous forme de texte mathématique. Le nouveau calcul dérive la moyenne et la demi-différence de facteurs fournis. Le critère exige une recherche de facteurs automatisée, exclue par la limite de sécurité. |
| REC-05 | `audit_generated` reçoit des clés complètes et compare directement les facteurs qu’elles contiennent. Deux PGCD sont désormais calculés sur des exemples fixes, dont un témoin copremier. L’analyse de modules publics pour extraire des facteurs reste exclue. |
| REC-06 | La vue Calculs RSA lit les paramètres de session. Le vecteur publié contient déjà l’exposant privé. La reconstruction automatique depuis des paramètres publics reste exclue par la limite de sécurité. |
| REC-08 | Le chronomètre compare le temps à un seuil une fois l’opération terminée. Les 512 essais concernent la génération pédagogique. Le critère demande un mécanisme d’arrêt en cours dans le moteur d’attaque, qui demeure indisponible. |
| REC-12 | La fonction de génération du défi fournit une clé publique et un message clair. La validation attend le chiffré entier. Le défi initial requiert la récupération depuis des paramètres publics, ce qui dépend des capacités exclues ci-dessus. |

Les blocages de factorisation et de récupération concernent les fonctionnalités pouvant automatiser l’extraction de paramètres privés. L’emploi de clés synthétiques ne change pas cette limite. La restriction d’écriture du workspace a requis des autorisations pour créer la branche, mettre à jour les fichiers et reconstruire Docker. Elle n’a empêché ni l’exécution des contrôles ni la compilation.

## Résultats scientifiques

- Le vecteur publié vérifie `211 × 223 = 47053`, `φ(n) = 46620`, `e × d mod φ(n) = 1`, et l’aller-retour `42 → 46910 → 42`. [Vecteur](../data/test_vectors/rsa.json) · [Tests](../tests/test_education.py)
- Les exemples fixes vérifient un reste de 1 puis deux restes nuls sur 221, l’identité `221 = 15² − 2²`, et les PGCD 11 et 1 des paires retenues. La démonstration effectue trois divisions, un calcul sur une paire de facteurs déjà donnée et deux évaluations de PGCD, sur des opérandes inférieurs à 256.
- La collecte sur 190 lots contient 190 lignes de génération, 180 lignes d’audit et 190 lignes pour chacune des deux phases et l’aller-retour. Les 940 lignes sont valides dans leur budget. Les valeurs CSV et JSON coïncident. Pour chaque lot, le temps d’aller-retour est la somme des deux intervalles mesurés. Aucune expérience de cryptanalyse n’a été exécutée. [Mesures](../data/results/benchmark.csv) · [Métadonnées](../data/results/metadata.json)
- Sur les 10 références OAEP de 2048 bits, les médianes en millisecondes sont 71,904 pour la génération, 0,112 pour le chiffrement, 1,329 pour le déchiffrement et 1,451 pour l’aller-retour. Une médiane d’aller-retour s’obtient à partir des totaux de chaque lot. [Statistiques](../data/results/summary.csv)

Le tableau complet est dans [PROJECT_STATUS.md](PROJECT_STATUS.md). Les commits du sprint sont locaux. La CI distante reste en attente d’une publication.
