# Laboratoire 01

Ouvrir `/Game/FirstPerson/Lvl_FirstPerson` et lancer une partie. Les textures et le matériau sont inclus dans le jeu. Les deux programmes de ce dossier servent uniquement à les redessiner.

## Parcours

- Maintenir le clic droit face à la tourelle pour intercepter un projectile. Un tir réussi remplit la réserve. Le viseur et la cible passent à l’orange.
- Viser le récepteur et appuyer sur le bouton gauche. Chaque renvoi consomme une charge. Si le tir manque sa cible, une nouvelle capture est possible.
- Le passage au vert signale que le sas est ouvert. Entrer dans le couloir pour afficher le bilan, ou revenir dans la salle pour chercher les archives.
- Maintenir E devant chaque rangée de consoles pour lire l’archive correspondante. Chaque archive compte une seule fois par partie. Les deux lectures débloquent le dernier message d’Anna dans le bilan.
- Maintenir Tab pour consulter les commandes.

## Réglages du niveau

`BP_FirstPersonGameMode` utilise `BP_LabHUD`. Celui-ci mémorise le récepteur au lancement et lit l’état réel du personnage et du récepteur. Les lectures des bornes restent locales à la partie. Le jeu reste jouable sans ouvrir les archives.

Les repères flottants utilisent les coordonnées de la salle en centimètres, projetées depuis la caméra. Après un déplacement des objets, ajuster les entrées de Select Vector et Project dans le graphique du HUD.

| Repère | X | Y | Z |
| --- | ---: | ---: | ---: |
| Tourelle | 1300 | -645 | 207 |
| Récepteur | 958 | -361 | 236 |
| Sas | 1189 | 0 | 290 |
| Archive A | 127 | -856 | 220 |
| Archive B | 127 | 856 | 220 |

La lecture est disponible pour X entre −504 et 431 et Y entre −1010 et −586 ou entre 586 et 1010. Le bilan apparaît dans le sas alimenté pour X entre 1325 et 1590 et Y entre −176 et 176. Ces limites se règlent avec les nœuds In Range du HUD.

## Redessiner les textures

- Sur Windows avec Segoe UI, exécuter `python Build_LabUI.py` avec Pillow installé. Chaque texture de l’interface contient quatre bandes égales, numérotées à partir de zéro. Les indices verticaux utilisés pour le compteur des archives sont 0, 1 et 2.
- Exécuter `python Build_Cryo.py` avec Pillow et NumPy pour refaire la texture des bulles. Le matériau additif `M_Lab_Coolant` de `BP_Lab01` anime les six cuves sans collision.
- Dans Unreal, réimporter les PNG modifiés depuis ce dossier dans les textures correspondantes de `/Game/ContreCoup/UI`. Les PNG générés sont ignorés par Git. Les fichiers Unreal contiennent les images nécessaires.

## Réveil en cryostase

La caméra CryoView de BP_Lab01 donne le point de vue initial. BP_LabHUD fait la transition vers la vue du joueur, anime les paupières puis affiche le message d’Anna après environ quatre secondes.

- Espace passe le réveil et mène au message.
- E ou Entrée ferme le message et rend le contrôle au joueur.
- La tourelle reste en veille pendant la lecture. Elle reprend sa cadence après un court délai de sécurité.
- Le tir de la tourelle est bleu. Le renvoi du joueur est orange.

Le réveil se rejoue au lancement du niveau. Le message attend la confirmation du joueur, sans compte à rebours. La séquence dépend de la présence du laboratoire, du récepteur et de la tourelle dans ce niveau.

Pour redessiner le message et les indications, exécuter `python Build_Wake.py` sur Windows avec Pillow, NumPy et la police Segoe UI. Réimporter ensuite les textures correspondantes dans `/Game/ContreCoup/UI` en conservant la compression UserInterface2D, le filtrage bilinéaire et l’absence de mipmaps.
