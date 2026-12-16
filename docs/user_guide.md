# Guide utilisateur

**Livraison finale.** Lancez `Start-RSA-X-Lab.ps1` depuis PowerShell. Dans Défi RSA, en bas de la page, générez un challenge inédit : la faiblesse reste masquée. Présentez p, q, φ(n), d et le message entier. Le score survit au redémarrage, et l’export JSON ne contient que les paramètres publics et les verdicts. Les données officielles du professeur restent attendues. [Fiche de recette du sujet 4](TEACHER_REQUIREMENTS.md).

**Sprint 15.** Suivez le panneau « Votre parcours actif avec cette clé » ; retournez au parcours actif pour lancer une nouvelle opération. Dans Défi RSA, vous pouvez proposer deux facteurs pour la clé sélectionnée et retrouver votre score par clé. Voir [le journal Sprint 15](sprint_15.md).

**Sprint 14.** Pour un parcours de recherche sur la clé sélectionnée, suivre les six étapes du [journal technique](sprint_14.md). Les limites décrites dans les anciennes sections concernent leur version historique.

| Page | Action |
| --- | --- |
| Vue d’ensemble | Consulter les mesures enregistrées et ouvrir une étape du laboratoire. |
| Générateur RSA | Choisir le scénario et la taille pédagogique, générer les clés, exporter le public, chiffrer et déchiffrer un message. |
| Audit des clés | Auditer le dernier lot, sélectionner un exemple fixe et exécuter sa trace avec un délai et un plafond d’étapes. |
| Calculs RSA | Vérifier le vecteur publié, voir les relations de la clé générée et les blocs du dernier message. |
| Mesures | Filtrer par scénario, opération et taille. Choisir un graphique ou télécharger les données filtrées. Les sélections distinguent chiffrement, déchiffrement et aller-retour complet. |
| Défi RSA | Créer un énoncé, saisir un chiffré décimal et le vérifier. La solution est révélée sur action explicite. Quatre questions séparées proposent une correction et un score de session. |
| Rapports | Télécharger les observations, les paramètres de collecte et un graphique HTML autonome. |

Pour la démonstration, choisir « Premier réutilisé » et une taille de 24 bits. L’audit doit indiquer la réutilisation pour les deux clés. Revenir ensuite au générateur et vérifier un aller-retour sur « Soutenance RSA ».

Pour le notebook, sélectionner le noyau Python de `.venv` dans VS Code avec l’extension Jupyter, puis exécuter les cellules dans l’ordre. Les commandes de reproduction du benchmark figurent dans le [README](../README.md). Les sources et PDF académiques sont conservés dans le workspace local.

Dans Mesures, utilisez les filtres de la section arithmétique pour comparer les exemples de Fermat aux distances 4 et 12. Dans Audit, relancez une trace avec une limite d’une étape pour voir un résultat partiel. Pour le lot historique, l’option CLI `--deadline-ms` supervise la durée du lot entier et préserve les exports existants en cas d’arrêt.

## Atelier interactif et clés de session

Le sélecteur **Clé du laboratoire** est commun au Générateur, à l’Audit, à Calculs RSA et à Mesures. SQLite enregistre chaque clé avec son UUID, le scénario, l’heure UTC et le lot. Les chiffrés, les résultats et les mesures restent associés à leur clé ou à leur lot. Générer un lot le sélectionne. Un rechargement restaure la dernière clé sélectionnée lorsqu’elle existe.

Dans **Audit des clés**, l’onglet **Atelier paramétrable** accepte au plus huit candidats explicites, deux facteurs impairs connus ou deux entiers pour Euclide. Les opérandes saisis sont bornés à 4 095. Ces champs sont indépendants du module de la clé sélectionnée. Le bouton d’identité sur une clé du laboratoire utilise uniquement les facteurs déjà détenus et affiche le calcul sur demande. Les exemples du cours restent dans **Préréglages**.

Le formulaire affiche les étapes et la durée mesurée. **Réinitialiser le calcul** vide les champs et la trace courante. Les exports de l’atelier contiennent cette trace. **Mesures enregistrées du laboratoire** permet de filtrer les opérations d’une clé et d’exporter le journal sans les messages ni les paramètres privés générés. La section **Exercices indépendants enregistrés** conserve les calculs séparément et permet de rouvrir leurs traces.

### Gestion des clés et du stockage

Dans **Clés enregistrées**, saisissez un UUID, un scénario, une taille ou un module pour filtrer le catalogue. Sélectionnez deux clés pour comparer leurs paramètres publics. Pour supprimer la clé sélectionnée, ouvrez **Supprimer la clé sélectionnée**, confirmez l’UUID affiché et cliquez sur **Supprimer définitivement**. Les chiffrés et mesures de cette clé sont retirés. Un lot partagé reste disponible tant qu’une de ses clés existe.

Sous Windows, le stockage Python utilise `%LOCALAPPDATA%\RSA-X-Lab`. Sur les systèmes compatibles XDG, il utilise `$XDG_STATE_HOME/rsa-x-lab` ou `~/.local/state/rsa-x-lab`. La variable `RSA_X_LAB_STORAGE_DIR` permet de choisir un autre dossier local. Docker Compose utilise le volume nommé `lab-data` et le conserve au redémarrage. La commande `docker compose down --volumes` retire ce volume.

L’ancienne version gardait ses résultats dans la session Streamlit. Une nouvelle connexion après rechargement ou arrêt du processus perdait ces objets. Les anciennes clés dont la session a déjà disparu ne peuvent pas être restaurées. Les nouvelles clés et mesures sont enregistrées dans SQLite.
