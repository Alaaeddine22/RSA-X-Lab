# Sprint 6 — Validation scientifique finale

Validation locale du 9 décembre 2026, sur `feature/final-validation` issue de `9f4a471`.

| Contrôle | Sprint 5 | Sprint 6 |
| --- | --- | --- |
| Pytest | 50 tests réussis | 87 tests réussis, zéro échec et zéro test ignoré. |
| Couverture de `src`, branches comprises | 96,31 % | 95,45 %. Le relevé du processus Pytest laisse à 0 % le point d’entrée des enfants, pourtant exercé via la supervision. |
| Collecte | 940 lignes | 940 lignes historiques intactes et 60 observations arithmétiques séparées. |
| Interface | Sept vues et exemples fixes | Sept vues vérifiées dans Edge sur le conteneur, démonstration lancée et 87 tests affichés depuis la recette. |
| Docker | Conteneur sain | Configuration, construction, démarrage et `ps` vérifiés. HTTP 200 sur `/` et `/_stcore/health`. |
| Critères | 12 PASS, 6 BLOCKED | 12 PASS, 6 BLOCKED sur les exigences initiales. |

Les deux commandes Pytest demandées ont été exécutées. Ruff, le formatage Ruff et `pip check` ont réussi. Le conteneur a chargé les mesures historiques et les nouvelles observations, vérifié le vecteur RSA et exécuté un processus enfant. Le rapport et la présentation compilés comptent respectivement 6 et 12 pages. Tectonic a signalé l’absence de configuration Fontconfig sous Windows et a terminé avec succès.

## Résultats observés

- Sur les deux cas de Fermat, les distances connues valent 4 et 12, les demi-différences 2 et 6. Les deux traces comptent chacune deux étapes. Le calcul des identités ne mesure aucune recherche de facteurs.
- Euclide produit 3 divisions et un PGCD de 11 sur la paire avec facteur partagé. La paire témoin produit 6 divisions et un PGCD de 1. Le vecteur RSA confirme `42 → 46910 → 42`.
- Les 60 essais de collecte sont terminés et valides. Le CSV et le JSON coïncident. Les médianes de calcul sont de 15,40 µs pour les divisions, 18,35 et 20,10 µs pour les deux identités, et 30,50 et 27,95 µs pour les deux traces d’Euclide. Le calcul du vecteur RSA inclut le chargement conditionnel de ses modules. Ces valeurs ne portent sur aucune factorisation. [Observations](../data/results/demonstrations.csv)
- Un test a démarré un processus témoin, constaté son interruption avant l’écriture de fin et récupéré ses ressources. Un deuxième test a vérifié que le lot RSA interrompu préserve l’export précédent. Un lot supervisé achevé a produit 90 observations dans un dossier temporaire de validation.
- La vue Défi propose quatre exercices à correction automatique, conserve le score par session et permet toujours le défi de chiffrement du Sprint 5.

## Soutenance

Présenter les deux distances de Fermat à partir des facteurs donnés. Lancer ensuite Euclide avec un plafond d’une étape pour montrer une trace partielle. Dans Mesures, comparer la durée du calcul à celle du processus et afficher les résultats historiques séparément. Terminer par les critères ouverts. [Script vidéo](demo_video.md) · [Audit final](FINAL_AUDIT.md) · [Tableau de recette](ACCEPTANCE_REPORT.md)
