# Sprint 15 — parcours guidé et traçabilité des résultats

Base : archive livrée au Sprint 14. Aucun changement du périmètre des recherches classiques (16 et 24 bits, clés internes) ni du mode modulaire quantique (15 et 21). Pas de changement de schéma SQLite, pas de publication ni de support académique.

## Parcours guidé

La vue d’ensemble, Générateur, Audit et Calculs RSA affichent cinq étapes de la clé du catalogue : génération, chiffrement, audit, recherche et restitution d'un message. Le panneau est calculé sur les données enregistrées, pas sur des cases statiques. Un lien propose l'étape suivante. Le résultat est lié à la clé ; une autre clé commence son propre parcours.

Le sélecteur d'observation distingue consultation historique et parcours actif. Le bouton « Revenir au parcours actif » efface la sélection historique sans supprimer les résultats. En mode historique, la validation RSA indépendante affiche exclusivement la validation protégée de l'observation choisie. La validation d'une recherche active mémorise l'identifiant de cette recherche et du chiffré, pour éviter une confusion lors d'un nouveau calcul ou changement de message. Une validation sans identifiant (Sprint 14) reste consultable historiquement ; elle doit être relancée pour être attribuée à la recherche active.

## Défi dynamique de décomposition

L'onglet Défi RSA ajoute un entraînement sur la clé pédagogique sélectionnée. Saisir les deux facteurs proposés ; la correction distingue égalité du produit, primalité et distinction. Les réponses invalides sont signalées. Seuls verdicts et durées sont conservés et exportés ; les facteurs proposés ne sont pas stockés. Le score par clé survit au rechargement et ne se mélange pas aux autres exercices. Ce n'est pas l'évaluation officielle : l'énoncé, les données et le barème de l'enseignant restent nécessaires.

## Validation et compatibilité

La copie de données issue du Sprint 14 contenait sept clés, treize observations et deux simulations ; elle est relue sans changement de schéma ni perte. Les validations anciennes sans provenance de recherche restent non attribuées au parcours courant. Le test de parcours vérifie également une deuxième clé, la reprise dans une nouvelle session et les scores distincts.

Les archives scientifiques et la collecte de 72 recherches sont conservées sans modification. Le bilan local des 18 critères reste celui du Sprint 14 (17 PASS, dont validations historiques Docker et supports académiques, et 1 BLOCKED pour le défi officiel), conditionné au périmètre de cours convenu. Docker et le contrôle visuel Edge ne sont pas réexécutables dans cette instance Linux isolée.

### Preuves d'interactions et de fonctionnement

- Parcours AppTest sur huit vues : cinq clés distinctes, chiffrement de « bonjour », division d’essai, Fermat, validation et restitution du message, Mesures et Rapports, défi, deux simulations modulaires de Shor (15 et 21, 512 tirages chacune), lot PGCD.
- Test ciblé de traçabilité : observation historique en lecture seule, nouvelle recherche invalidant l'attribution de la validation antérieure, deux messages de la même clé, contrôle de la restitution du deuxième message, puis défi de décomposition (réponse incorrecte et correcte) avec score 1/2 conservé après nouvelle session. La deuxième clé ne reprend ni recherche ni score.
- Deux démarrages du serveur : HTTP 200 sur / et /_stcore/health. Sept clés et deux simulations relues après arrêt et redémarrage.
- Contrôles Ruff, formatage et pip check réussis.

- Suite finale : **187 tests réussis, zéro échec, zéro test ignoré, couverture du moteur 92,50 % avec branches**. Le test enrichi de deux messages et le test UI quantique ont aussi réussi séparément.
