# Validation technique de la livraison finale

La recette Windows de référence a exécuté **192 tests**, avec **192 réussites**, **0 échec**, **0 test ignoré** et **94,43 % de couverture avec branches** de `src`. Le seuil du projet est de 90 %. Ruff, le contrôle de formatage et `pip check` ont réussi. La validation Linux précédente avait enregistré 192 réussites et 92,21 % de couverture avec branches.

La répétition dans le clone de publication a confirmé les 192 réussites avec 94,38 % de couverture. Une branche de moins a été parcourue lors du choix aléatoire du module témoin du défi inédit. Les rapports de couverture mesurent le même code, avec les mêmes tests.

Le premier passage Windows a révélé un dépassement du délai de 3 000 ms au démarrage d’une démonstration supervisée. Le délai par défaut est désormais de 5 000 ms. Le test de trace partielle a réussi lors de la réexécution complète. Dans Edge, le préréglage limité à une étape a affiché le calcul effectué et le message d’arrêt au plafond.

## Docker Desktop et Edge

Docker Desktop 4.99.0, moteur 29.9.3 et Compose 5.7.0 ont construit l’image et démarré le service `healthy`. Les routes `/` et `/_stcore/health` ont répondu HTTP 200. Le test `docker compose exec -T lab python -m src.runtime_smoke --http` a vérifié les parcours métier dans un catalogue temporaire distinct.

Les huit vues ont été parcourues dans Microsoft Edge 159.0.4402.55. Les contrôles ont couvert la génération de clés, le chiffrement de « bonjour », la division d’essai, Fermat, le PGCD sur un lot interne, le plafond d’étapes et le recalcul des paramètres RSA avec restitution du message sélectionné. Une clé de 32 bits a servi au chiffrement et l’interface a restreint la recherche de facteurs aux clés de 16 et 24 bits.

Les graphiques de Mesures ont utilisé les observations du laboratoire et les collectes archivées. Les téléchargements CSV et JSON ont donné les mêmes huit observations et les mêmes 17 champs publics dans le cas vérifié. Le défi de décomposition a accepté une proposition correcte, et le défi inédit généré a gardé son scénario masqué. Les simulations modulaires Aer ont retrouvé les facteurs de 15 et de 21 après 512 mesures chacune.

Le catalogue de recette a retrouvé six clés, les chiffrés, les historiques RSA et Aer et le défi après rechargement de la page et recréation du conteneur. Le volume et le secret de l’instance principale ont été conservés.

## Données et périmètre

La collecte classique contient 72 observations, dont 60 recherches avec facteurs attendus et 12 témoins copremiers. Les neuf cellules de code du notebook ont produit quatre figures Plotly lors de la vérification. Les résultats de validation consommés par le tableau de bord sont publiés dans `data/results/validation.json`.

La matrice de recette compte 16 critères validés et deux critères ouverts. Le défi officiel attend l’énoncé, les données inédites et le barème de l’enseignant. Le rapport et la présentation restent suspendus. La vidéo reste à enregistrer. [Matrice de recette](ACCEPTANCE_REPORT.md) · [Exigences de l’enseignant](TEACHER_REQUIREMENTS.md)
