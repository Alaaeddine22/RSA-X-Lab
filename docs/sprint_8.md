# Sprint 8 · Intégration scientifique

Le point de départ `fe9ce05` a été testé dans une copie isolée. Les 114 tests passent avec **96,19 %** de couverture de branches et d’instructions de `src`. La branche locale `feature/scientific-integration` reprend ce commit.

| Avant | Après |
| --- | --- |
| La clé était partagée par certaines pages. Les rapports affichaient les collectes archivées. | Générateur, Audit, Calculs, Mesures et Rapports partagent la clé et l’observation sélectionnées. Rapports propose aussi un export de lot. |
| Les observations connaissaient généralement la clé, avec un historique de messages séparé. | Les nouveaux relevés de chiffrement et de déchiffrement pointent vers le message correspondant. Les nouveaux instantanés d’audit et de calcul sont protégés et liés à leur observation. |
| L’atelier mélangeait l’identité de la clé et les exercices à petits opérandes. | Le mode Clé du laboratoire vérifie les entiers exacts générés. Le mode Exercice indépendant conserve sa limite de 4 095, ses candidats fournis et ses préréglages facultatifs. |
| Les mesures récentes présentaient une durée par identifiant. | Les graphiques du catalogue comparent les opérations, les tailles, les étapes et les états consignés. Les séries archivées restent séparées. |
| Le défi offrait un exercice généré et des questions en session. | Le parcours supplémentaire propose trois niveaux d’exponentiation, deux indices, une correction et un score persistant. |

## Parcours de vérification

1. Générer une clé pédagogique et chiffrer deux messages. Déchiffrer le premier depuis le sélecteur de messages.
2. Dans le champ Expérience enregistrée, sélectionner l’observation de ce déchiffrement. Retrouver le même chiffré dans Calculs RSA, la mesure dans Mesures et les métadonnées publiques dans Rapports.
3. Sélectionner une autre clé. Vérifier que ses paramètres, son audit et ses messages sont propres à sa sélection. Revenir à la première clé pour retrouver son observation.
4. Sous Audit des clés, comparer l’identité avec les facteurs détenus de la clé et un exercice manuel. Vérifier la correction du défi et retrouver son score après rechargement.
5. Comparer l’export d’une observation et l’export de tout le lot. Vérifier la suppression explicite d’une clé en conservant les autres clés et traces indépendantes.

## Résultats et interprétation

- Les tailles 16, 24, 32, 40, 48 et 64 bits sont vérifiées en entier Python. Les tests vérifient `n = pq = a² − b²`, valident la clé et rejettent un module incohérent.
- Les exemples connus à distance 4 et 12 donnent respectivement les demi-différences 2 et 6. Le nombre d’étapes de vérification est fixé par le calcul exécuté. La dispersion des durées ne permet pas d’estimer le coût d’une recherche de facteurs.
- Les collectes versionnées restent à **940 opérations RSA + 60 démonstrations supervisées**. Le catalogue local se remplit au fil des actions. Aucun taux d’attaque ne peut être calculé. Les relevés migrés dont l’état ou le message n’était pas enregistré restent non classés ou sans lien.
- Les six objectifs scientifiques ouverts restent REC-03, REC-04, REC-05, REC-06, REC-08 et REC-12. Le jeu de données de l’enseignant n’a pas été fourni. [Recette complète](ACCEPTANCE_REPORT.md)


## Recette exécutée

| Vérification | Résultat |
| --- | --- |
| Pytest et couverture de branches | 126 tests réussis, dont les 114 d’origine. Couverture de `src` à 95,99 %, au-dessus du seuil de 90 %. |
| Ruff et dépendances | Linting, formatage et `pip check` réussis dans l’environnement virtuel du projet. |
| Docker Compose | Configuration, construction et démarrage vérifiés dans un projet de test isolé avec un volume nommé. Le conteneur était sain, `/` et `/_stcore/health` ont répondu HTTP 200. |
| Persistance sous Edge | Cinq clés distinctes créées dans l’interface. Le rechargement et le redémarrage Docker ont restitué les cinq clés et leurs mesures. La première clé a restitué son message. La suppression confirmée de la cinquième clé a préservé les quatre autres et les mesures de la première. |
| Migration et confidentialité | Les tests ouvrent une base v0, relisent ses traces et vérifient l’exclusion des messages et valeurs privées des rapports. |
| Supports académiques | Le rapport et la présentation ont été compilés avec Tectonic en cache local. Le script vidéo a été adapté au parcours Sprint 8. |

Le volume d’essai isolé a été créé pour la recette et nettoyé à sa fin. Le service Docker existant et son volume sont conservés sur le poste. Les archives versionnées de mesures restent identiques à celles de la branche de départ. Les liens directs testés ont conservé la navigation française après le redémarrage.


## Captures Edge sur le conteneur de recette

- [Calculs RSA](images/sprint8-calculs.png)
- [Mesures](images/sprint8-mesures.png)
- [Rapports](images/sprint8-rapports.png)
- [Défi RSA](images/sprint8-defi.png)

## Fichiers modifiés

- Catalogue et exports publics · [lab_store.py](../src/lab_store.py), [laboratory.py](../src/reporting/laboratory.py).
- Démarrage et navigation · [Dockerfile](../Dockerfile), [streamlit_app.py](../streamlit_app.py), [app/Home.py](../app/Home.py), [home.py](../app/components/home.py).
- Vues · [Générateur RSA](../app/pages/01_RSA_Generator.py), [Audit des clés](../app/pages/02_Attack_Center.py), [Calculs RSA](../app/pages/03_Key_Recovery.py), [Mesures](../app/pages/04_Benchmark.py), [Défi RSA](../app/pages/05_Challenge.py), [Rapports](../app/pages/06_Reports.py).
- Composants · [lab_session.py](../app/components/lab_session.py), [arithmetic_workshop.py](../app/components/arithmetic_workshop.py), [classroom_challenge.py](../app/components/classroom_challenge.py), [charts.py](../app/components/charts.py), [demonstrations.py](../app/components/demonstrations.py), [lesson_results.py](../app/components/lesson_results.py), [session_results.py](../app/components/session_results.py).
- Tests · [test_scientific_integration.py](../tests/test_scientific_integration.py).
- Documentation · [README](../README.md), [statut](PROJECT_STATUS.md), [recette](ACCEPTANCE_REPORT.md), [contrats](interface_contract.md), [méthodologie](methodology.md), [sécurité](security.md) et ce journal.
- Supports locaux · rapport et présentation archivés hors dépôt au Sprint 10. [Détails](sprint_10.md)
- Captures d’interface · les quatre images PNG liées ci-dessus.
