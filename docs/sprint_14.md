# Sprint 14 — recherche classique et simulation modulaire

Base reçue : archive Git du commit 445109a (Sprint 13). Travail et tests effectués dans une copie isolée Linux. Aucun accès au répertoire Windows, aucun push. Supports académiques suspendus.

## Parcours utilisateur

1. Dans Générateur RSA, créer une clé pédagogique de 16 ou 24 bits et chiffrer un message, par exemple « bonjour ».
2. Dans Audit des clés, conserver la même clé et ouvrir Clé du laboratoire. Le module est chargé depuis SQLite. Choisir Division d’essai ou Fermat et lancer la recherche pédagogique. Pour PGCD, générer d'abord un lot à facteur partagé.
3. Le résultat indique les facteurs calculés, le verdict et les étapes. Un plafond ou délai dépassé indique une interruption, pas une décomposition.
4. Dans Calculs RSA, valider le résultat de la recherche et le message enregistré. Les paramètres sont recalculés à partir du résultat (pas à partir de la clé privée originale). Le test indépendant porte aussi sur l'entier 42.
5. Mesures et Rapports présentent les observations persistantes et les exports publics. La nouvelle collecte instrumente les trois méthodes de recherche ; les jeux de données précédents sont conservés.
6. Dans Laboratoire quantique, choisir 15 ou 21 et activer le mode modulaire, puis lancer 512 tirages. L'estimation de période et les facteurs obtenus sont distingués des références.

## Validation exécutée

- Avant modification : 175 tests réussis.
- Après modification : 184 tests réussis, aucun échec, couverture moteur avec branches de 92,09 % (seuil : 90 %). Ruff, formatage et pip check réussis.
- Parcours par interactions des widgets Streamlit AppTest : huit vues, cinq clés distinctes, chiffrement du message « bonjour », division et Fermat, restitution du message à partir des paramètres recalculés, mesures/rapports, deux simulations quantiques, lot PGCD, persistance du catalogue.
- Service Streamlit démarré et redémarré, HTTP 200 sur / et /_stcore/health pour les deux exécutions. Les données conservées ont été relues.
- Docker non installé et navigateur visuel incapable d'accéder à l'instance locale depuis cet environnement. Le contrôle visuel Edge et la reconstruction Docker du Sprint 14 ne sont **pas** revendiqués.
- Collecte : 72 mesures sur les configurations de 16 et 24 bits (6 répétitions), 72 résultats conformes aux attentes, dont 12 cas témoins copremiers. Les durées de calcul ne comprennent pas le démarrage du processus.
- Quantique : deux exécutions de 512 tirages : N=15, période 4, facteurs 3 et 5 ; N=21, période 6, facteurs 3 et 7. Les périodes ne sont pas fournies au circuit modulaire. Ce n'est pas une implémentation générale pour de grands modules.

## Limites et conservation

La recherche classique est dédiée aux clés synthétiques du catalogue de 16 et 24 bits. Elle est limitée à 8 192 étapes et à un délai paramétrable. La référence OAEP 2048 et les tailles supérieures ne sont pas des cibles de recherche. Les mesures et verdicts sont enregistrés ; les résultats privés restent chiffrés, les exports publics les omettent. Les données du poste et son secret ne sont pas inclus dans l'archive.

La matrice locale propose 17 PASS (dont les preuves historiques Docker et supports académiques) et 1 BLOCKED (défi officiel). Ce résultat suppose que l'enseignant accepte le périmètre pédagogique de 16 et 24 bits pour les recherches classiques. Le texte inédit, les données et le barème du défi officiel restent requis.

Aucun rapport PDF, source LaTeX ou présentation n'a été créé.
