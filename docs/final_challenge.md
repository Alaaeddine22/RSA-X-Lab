# Défi inédit de l’enseignant

**Livraison finale :** un challenge inédit de 16 bits est généré dans une table SQLite distincte du catalogue. Les deux modules publics, l’exposant et le chiffré sont affichés ; le scénario et les réponses de référence sont protégés par Fernet. Le moteur vérifie la proposition de l’élève, sans effectuer une recherche automatique dans ce défi. Le scénario est révélé uniquement lorsque toutes les réponses sont correctes. Le score, les tentatives et l’export public sont persistants. Ce challenge ne remplace pas les données inédites de l’enseignant.

Sprint 15 : un défi dynamique de décomposition corrige deux facteurs proposés sur une clé de cours du catalogue. Le score est conservé par clé. L’évaluation officielle reste indisponible.

Mise à jour Sprint 14 : la chaîne de recherche et validation fonctionne sur les petites clés de cours du catalogue. Le défi officiel reste bloqué faute d’énoncé, de données inédites et de barème. Les descriptions suivantes retracent le périmètre des jalons précédents.

**REC-12 · BLOCKED.** Le jeu de données officiel et son barème ne figurent pas dans le workspace. Le volet officiel de récupération ne peut pas être évalué sans ces données ; la validation de cours reste disponible. Le résultat des exercices de cours ne permet pas d’évaluer le défi officiel.

| Parcours | Entrées | Preuve disponible |
|---|---|---|
| Exponentiation modulaire | Vecteurs publics de trois niveaux et reste saisi par l’élève | Deux indices progressifs, correction calculée, score et historique SQLite. |
| Calcul RSA généré | Clé synthétique, message entier et proposition de l’élève | Chiffré modulaire de référence calculé par le laboratoire. |
| Défi inédit | Énoncé, données et barème à fournir par l’enseignant | Aucune soumission académique évaluée. |

Pour la recette académique, consigner la référence du jeu reçu, les objectifs et le barème communiqués, les vérifications effectivement réalisées et les limites du périmètre autorisé. Reporter ensuite le statut dans la matrice REC. Les données officielles et les réponses d’élèves restent dans le workspace prévu par l’enseignant.

Le test de l’historique d’entraînement vérifie le changement de niveau, les indices et la réouverture du score. [Tests du parcours](../tests/test_scientific_integration.py) · [Matrice de recette](ACCEPTANCE_REPORT.md)

## État d’attente

La vue Défi RSA affiche les trois éléments attendus de l’enseignant · l’énoncé, les données inédites et le barème. Les réponses et les scores actuellement enregistrés sont ceux de l’entraînement. La recette n’a évalué aucune soumission officielle.
