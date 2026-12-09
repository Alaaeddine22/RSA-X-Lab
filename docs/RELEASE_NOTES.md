# Notes de version · v0.9.0

Version intermédiaire fonctionnelle intégrant les Sprints 0 à 6. La recette locale a exécuté 87 tests avec succès, atteint 95,45 % de couverture de `src`, et validé Docker Compose, les sept vues et les routes HTTP de l’application.

## Contenu

- Génération RSA pédagogique et référence OAEP 2048 bits. Chiffrement, déchiffrement, audit et vérification de vecteurs.
- Six démonstrations interactives sur des opérandes publiés, traces de calcul et supervision par délai et plafond d’étapes.
- Défi de chiffrement et quatre questions à correction automatique avec score par session.
- 940 observations historiques et 60 observations arithmétiques. Exports CSV et JSON et captures réelles de l’application.

## Limites scientifiques

La recette compte **12 PASS et 6 BLOCKED**. Les critères REC-03, REC-04 et REC-05 concernent l’automatisation de la factorisation. REC-06 couvre la reconstruction privée et REC-12 le défi de récupération. REC-08 vise l’arrêt d’un moteur de cryptanalyse indisponible. La supervision des opérations livrées dispose de ses propres preuves. [Recette](ACCEPTANCE_REPORT.md)

Le dépôt public contient le code, les tests, les données synthétiques et la documentation technique. Le rapport académique, la présentation, leurs sources et le script de soutenance restent dans le workspace local.

## Démarrage

```powershell
docker compose up --build -d
```

Le service est accessible sur [localhost:8501](http://localhost:8501). [Guide de démarrage et de validation](../README.md)
