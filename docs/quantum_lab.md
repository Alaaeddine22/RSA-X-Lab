# Laboratoire quantique — Shor

Le mode historique exécute un circuit d’estimation de phase sur un **cycle connu**. Les nombres 15 et 21 nomment deux exemples publics du cours. Le circuit opère sur un registre abstrait de longueur 4 ou 6. Les produits 3 × 5 et 3 × 7 sont des références annoncées et vérifiées par multiplication. Depuis le Sprint 14, un second mode modulaire est disponible (voir ci-dessous). Aucune entrée de clé RSA du catalogue n’est disponible dans cette vue.

## Modèle scientifique

1. Les portes Hadamard placent les six qubits du registre de phase en superposition.
2. Des déplacements contrôlés appliquent le modèle du cycle fourni. Ses phases sont les fractions k/r, où r est la longueur connue du cycle.
3. La transformée de Fourier quantique inverse concentre les résultats près des cases y pour lesquelles y/64 approche k/r.
4. La mesure par Aer produit un histogramme de chaînes binaires. À période 4, les quatre fractions sont représentées exactement sur la grille. À période 6, des probabilités se répartissent autour de plusieurs cases car quatre fractions se trouvent entre des points de la grille.
5. Dans Shor, l’estimation de phase s’applique à une opération modulaire dont la période peut renseigner sur des facteurs. Cette expérience pédagogique emploie une permutation cyclique explicite et s’arrête à l’estimation de phase. [Estimation de phase](https://qiskit.qotlabs.org/learning/courses/utility-scale-quantum-computing/quantum-phase-estimation) · [Fourier quantique](https://qiskit.qotlabs.org/learning/modules/computer-science/qft)

La validation exige une estimation unique qui correspond à la période encodée. Les probabilités affichées sont des fréquences empiriques. Le taux dans Mesures compte les validations sur toutes les tentatives enregistrées, y compris les échecs et interruptions.

## Périmètre et ressources

- Qiskit 2.2.3 définit les circuits et Aer 0.17.2 les simule localement sur CPU, sans compte ni clé API. [Qiskit](https://pypi.org/project/qiskit/2.2.3/) · [Qiskit Aer](https://pypi.org/project/qiskit-aer/0.17.2/)
- Les deux circuits utilisent 8 et 9 qubits, dont six mesurés. Le nombre de tirages est compris entre 128 et 2 048. La graine est 202610.
- Le délai de 20 s est appliqué au processus qui charge le moteur, transpile puis simule. Aer est configuré avec un thread et un plafond de 64 Mo pour le simulateur. La durée de simulation et le temps CPU sont relevés autour de l’appel Aer. La durée du processus couvre aussi le démarrage. [Options et moteur Aer](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.AerSimulator.html)
- Les 4 096 et 8 192 octets affichés estiment uniquement le vecteur d’état dense en précision complexe double. Chaque qubit supplémentaire double ce terme. Les clés RSA de 16 à 64 bits du catalogue nécessiteraient un circuit modulaire plus large. Les durées rapportées décrivent un simulateur classique local. La mémoire résidente maximale et la durée sur un ordinateur quantique physique ne sont pas mesurées.

## Utilisation

Sélectionner 15 ou 21, choisir les mesures, puis lancer la simulation. L’explication et le circuit sont disponibles avant l’exécution. L’historique restitue le UUID, la configuration, les comptages, l’état et les temps observés. Réinitialiser la vue remet les contrôles à leur valeur initiale et conserve les expériences. Dans Mesures, la catégorie Quantum Lab présente les durées et le taux de validation. Rapports télécharge les observations du simulateur en CSV et JSON.

Les données quantiques publiques ont leur propre table SQLite additive, sans relation avec les clés RSA. Le volume Docker du catalogue les conserve. Une interruption est enregistrée avec le temps du processus et son état, en gardant les durées et comptages manquants vides. [Journal du Sprint 10](sprint_10.md)

## Estimation de période sur les mesures

Le Sprint 11 superpose trois informations dans la lecture des résultats. La période fournie détermine le circuit. La masse dans les cases de référence assiste la validation de l’expérience. La période estimée provient d’un ajustement à l’histogramme mesuré.

Le programme examine par ordre croissant des grilles de 2 à 8 pics, arrondis sur 64 cases. Une grille est admissible si elle recueille au moins 65 % des tirages et si chaque case contient au moins la moitié des tirages qu’elle recevrait dans une distribution uniforme entre ses pics. À partir du Sprint 13, l’estimation exige au moins 128 tirages et deux cases observées. Plusieurs grilles admissibles donnent un histogramme ambigu. En l’absence d’une grille admissible unique, la période reste indéterminée. Le seuil est une règle pédagogique limitée à ces circuits, dont les phases sont idéales. Il ne constitue pas un intervalle de confiance.

La vérification publique emploie la période fournie et la base du cours. Elle contrôle le reste de x² − 1 et le produit des facteurs de référence. L’estimation s’arrête aux pics mesurés et ne recherche pas de facteurs. L’étalement des pics dû à la grille finie explique la masse inférieure à 100 % pour le cycle de période 6. [Mesures et résultats](sprint_11.md)

Les exports CSV et JSON distinguent la période encodée, la période estimée, l’état de l’estimation et sa concordance. Les facteurs de référence, leur produit vérifié et la congruence vérifiée concernent les valeurs fixées dans les exemples. Une estimation unique différente reste visible et invalide l’expérience au sens de la concordance. [Tests des verdicts](../tests/test_targeted_science.py)

## Sprint 14 — mode modulaire

Cocher **Mode modulaire : rechercher les facteurs sans période fournie**. Le circuit construit les permutations modulaires de base 2 à partir de N, sans utiliser sa période ni ses facteurs de référence pour sa construction. Six qubits de phase et 4 ou 5 qubits de travail sont utilisés (10 ou 11 au total). Les comptages permettent une estimation de période, puis la vérification des facteurs obtenus. Le post-traitement refusera une estimation impropre ou une décomposition invalide. Les références ne servent qu’à la comparaison ; l’export a un champ `encoded_period` nul dans ce mode.

| N | Tirages | Période estimée | Facteurs calculés |
| --- | --- | --- | --- |
| 15 | 512 | 4 | 3 × 5 |
| 21 | 512 | 6 | 3 × 7 |

Il s’agit d’une simulation de Shor restreinte à deux exemples, sur CPU, avec portes de permutation denses et estimation pédagogique sur une grille. Elle n’indique ni performance quantique matérielle ni capacité à casser RSA 2048. [Journal](sprint_14.md).
