"""Questions de cours distinctes du défi officiel."""

from dataclasses import dataclass

SCIENCE_PREFIX = "science:"


@dataclass(frozen=True, slots=True)
class Question:
    topic: str
    prompt: str
    options: tuple[str, ...]
    answer: int
    explanation: str


QUESTIONS = {
    "division": Question(
        "Factorisation",
        "Que signifie un reste nul quand l’élève vérifie un diviseur proposé ?",
        (
            "Le candidat divise l’entier.",
            "Les deux entiers sont premiers.",
            "Le quotient vaut zéro.",
        ),
        0,
        "Un reste nul dans la division euclidienne établit que l’entier est un multiple du candidat.",
    ),
    "proximite": Question(
        "Premiers proches",
        "Dans l’identité de Fermat, quelle demi-différence donnent les facteurs connus 13 et 17 ?",
        ("4", "2", "15"),
        1,
        "Le calcul (17 − 13)/2 donne 2. Le nombre 15 est la moyenne.",
    ),
    "pgcd": Question(
        "Facteurs communs",
        "Que signifie un PGCD égal à 1 pour les deux opérandes de l’exercice ?",
        ("Ils sont tous deux premiers.", "Ils sont égaux.", "Ils sont premiers entre eux."),
        2,
        "Deux entiers premiers entre eux ont 1 comme seul diviseur positif commun.",
    ),
    "rsa": Question(
        "Relations RSA",
        "Quel produit modulo φ(n) contrôle-t-on quand e et d sont déjà connus ?",
        ("e × d", "e × n", "p × q"),
        0,
        "La relation d’inversion valide e × d ≡ 1 modulo φ(n).",
    ),
    "periode": Question(
        "Recherche de période",
        "Quelle phase approximative correspond à la case 16 sur la grille à 64 cases ?",
        ("1/2", "1/4", "1/16"),
        1,
        "Le registre donne la fraction 16/64, égale à 1/4.",
    ),
    "shor": Question(
        "Algorithme de Shor",
        "Que montre le circuit à cycle fourni du laboratoire quantique ?",
        (
            "Une factorisation complète.",
            "Un temps mesuré sur un ordinateur quantique physique.",
            "Une estimation de phase simulée sur CPU.",
        ),
        2,
        "Les comptages viennent d’Aer. Le cycle du circuit et les facteurs du cas de cours sont fournis.",
    ),
}
