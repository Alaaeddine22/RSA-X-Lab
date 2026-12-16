# Vérification du sujet 4 — RSA-X-Lab

Référence : fiche fournie par l'étudiant, « Laboratoire de cryptanalyse RSA — Factorisation et mauvaises générations de clés ». Le projet utilise uniquement des clés synthétiques internes. Les tailles de recherche retenues sont 16 et 24 bits (le sujet parle de tailles contrôlées sans liste de tailles imposée). Les tailles 32, 40, 48 et 64 bits servent aux opérations RSA et aux vérifications ; la référence RSA-OAEP emploie 2048 bits. L'extension Shor ne figure pas dans les exigences du professeur.

## Objectifs et méthodologie

| Exigence de la fiche | Statut actuel | Fonction et preuve |
|---|---|---|
| RSA pédagogique et génération p, q, n, e, d | Validé | Générateur RSA, [moteur](../src/rsa/keygen.py), tests de six tailles et scénarios. |
| Factoriser des modules de tailles contrôlées | Validé dans le périmètre | Audit → Clé du laboratoire, [division et Fermat](../src/classroom_factorization.py) sur 16 et 24 bits, sans paramètres privés fournis. |
| Reconstituer φ(n) et d, valider par déchiffrement | Validé dans le périmètre | [Moteur de validation](../src/classroom_experiment.py), Calculs RSA ; le message chiffré « bonjour » est restitué avec les paramètres retrouvés. |
| Comparer les méthodes simples | Validé | Division d'essai, Fermat, PGCD, mesures de temps et étapes, [collecte](../data/results/classroom_search/). |
| Détecter des modules partageant un facteur | Validé | Génération de lots de deux clés à facteur réutilisé, calcul sur les seuls modules publics ; témoin copremier sans facteur. |
| Mesurer selon taille et proximité de p et q | Validé dans le périmètre | 72 mesures : deux tailles, deux scénarios de proximité, trois méthodes, 6 répétitions par combinaison. Graphiques Mesures et notebook ; temps du calcul hors démarrage du processus. |
| Étudier réussite et échec | Validé | 60 décompositions attendues et 12 témoins copremiers, limite d'étapes et délai réel testés. Le témoin négatif est un résultat attendu, pas une erreur du protocole. |
| Comparer les résultats et recommander de bonnes générations | Validé | Mesures, Rapports, [protocole](methodology.md), [sécurité](security.md). |
| Challenge inédit avec faiblesse non indiquée | Entraînement local validé ; officiel en attente | Défi RSA → Challenge inédit : deux modules internes anonymisés, n, e, chiffré entier ; l'élève soumet p, q, φ, d et le message. Le scénario n'est révélé qu'une fois le défi résolu. Les données et le barème inédits du professeur ne sont pas fournis. |
| Shor (extension) | Validé sur deux exemples | Aer CPU ; mode modulaire pour 15 et 21, et mode cycle fourni séparé. Pas de Shor général sur les clés du catalogue. |

## Livrables demandés

| Livrable | Situation dans cette version |
|---|---|
| Rapport LaTeX/PDF | Suspendu sur demande de l'étudiant, non inclus. |
| Documentation technique | Incluse dans docs/ : modèle et architecture, guides, captures historiques, résultats, tableaux et analyse ; huit vues contrôlées dans Edge. Les captures intégrées proviennent des jalons précédents. |
| Code, scripts, notebook, tests, README | Inclus. Les neuf cellules de code du notebook ont été exécutées et produisent quatre figures Plotly. Le fichier distribué est livré sans sorties intégrées. |
| Présentation PowerPoint/équivalent | Suspendue sur demande, non incluse. |
| Vidéo de 2 minutes | Non enregistrée ; anciens supports académiques non régénérés. |
| Résultats du challenge inédit enseignant | Non disponibles sans les données officielles. Entraînement aveugle local disponible. |

## Mesures issues de la collecte archivée

| Taille | Scénario | Division médiane (µs) | Fermat médiane (µs) |
|---|---|---:|---:|
| 16 bits | Proches | 6,0655 | 2,8015 |
| 16 bits | Éloignés | 5,6410 | 3,0295 |
| 24 bits | Proches | 133,6310 | 3,6015 |
| 24 bits | Éloignés | 83,5605 | 5,5780 |

Les données comparent de petites clés et des durées de calcul sur une machine. La médiane du nombre d'étapes Fermat à 24 bits est de 1 pour les facteurs proches, 22 pour les facteurs éloignés. Le nombre d'étapes et la durée dépendent du scénario et du module ; aucune extrapolation à RSA moderne.

## Vérification sous Windows

Docker Desktop 4.99.0 et Compose 5.7.0 ont construit et démarré le service local. Le service était `healthy`, les deux routes HTTP ont répondu 200 et le test de fonctionnement en conteneur a réussi. La recette a vérifié les huit vues dans Microsoft Edge et la persistance après rechargement puis recréation du conteneur. [Résultats détaillés](FINAL_VALIDATION.md)

Sur le poste Windows, démarrer Docker Desktop, puis exécuter `Start-RSA-X-Lab.ps1` avec PowerShell. Le script vérifie le moteur, la configuration Compose, la construction, la santé HTTP et exécute dans le conteneur un test métier isolé. La CI a reçu la même vérification. Ne jamais supprimer le volume pour résoudre un problème de démarrage sans sauvegarde et autorisation.
