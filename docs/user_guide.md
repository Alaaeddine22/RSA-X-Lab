# Guide utilisateur

| Page | Action |
| --- | --- |
| Vue d’ensemble | Consulter les mesures enregistrées et ouvrir une étape du laboratoire. |
| Générateur RSA | Choisir le scénario et la taille pédagogique, générer les clés, exporter le public, chiffrer et déchiffrer un message. |
| Audit des clés | Auditer le dernier lot pédagogique et lire les exemples annotés. |
| Calculs RSA | Vérifier le vecteur publié, voir les relations de la clé générée et les blocs du dernier message. |
| Mesures | Filtrer par scénario, opération et taille. Choisir un graphique ou télécharger les données filtrées. Les sélections distinguent chiffrement, déchiffrement et aller-retour complet. |
| Défi RSA | Créer un énoncé, saisir un chiffré décimal et le vérifier. La solution est révélée sur action explicite. |
| Rapports | Télécharger les observations, les paramètres de collecte et un graphique HTML autonome. |

Pour la démonstration, choisir « Premier réutilisé » et une taille de 24 bits. L’audit doit indiquer la réutilisation pour les deux clés. Revenir ensuite au générateur et vérifier un aller-retour sur « Soutenance RSA ».

Pour le notebook, sélectionner le noyau Python de `.venv` dans VS Code avec l’extension Jupyter, puis exécuter les cellules dans l’ordre. Après une nouvelle collecte, regénérer les données LaTeX avec `python -m scripts.prepare_report`. Depuis `docs/report`, lancer `tectonic main.tex` et `tectonic presentation.tex` ou compiler les deux fichiers avec une distribution LaTeX équipée de Babel français et PGFPlots.
