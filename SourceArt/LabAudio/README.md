# Son du laboratoire 01

Les ressources utilisées en jeu sont dans `/Game/ContreCoup/Audio`. Les fichiers WAV de ce dossier sont les sources finales pour réimportation, en PCM 16 bits à 48 kHz. Tous les sons sont intégrés dans le projet et fonctionnent hors ligne.

## Dialogues

Les quatre prises françaises d’Anna partagent la même voix fictive. Dans les valeurs par défaut de `BP_LabHUD`, la catégorie Audio permet de changer chaque réplique indépendamment. Le texte reste visible même quand aucune réplique n’est associée. Le groupe de voix `SC_Anna` limite la lecture à un seul message à la fois.

- **AnnaReveil** — À l’ouverture de la fenêtre. « Tu m’entends ? Une panne a interrompu ta cryostase. Le sas est verrouillé. J’ai coupé la tourelle, mais elle va redémarrer. Capte un tir et renvoie-le dans le cœur orange. Je t’attends de l’autre côté. »
- **AnnaArchiveA** — À la première lecture de la borne A. « La tourelle me suit des yeux. Deux secondes entre chaque tir. Juste assez pour respirer. »
- **AnnaArchiveB** — À la première lecture de la borne B. « Le cœur orange alimente le sas. J’ai renvoyé un tir dedans. Cette fois, la porte a bougé. »
- **AnnaSecret** — Dans le sas, si les deux archives sont réunies. « Il y a quelqu’un de l’autre côté. »

Espace passe le réveil. E ou Entrée ferme le message et coupe la voix en fondu. Le sas permet de retourner lire les archives manquantes avant de revenir pour entendre la dernière réplique.

## Effets

- Le HUD lance les boucles de ventilation et de liquide. La distance d’écoute des deux rangées de cuves se règle dans `ATT_Cuves`. Les deux points d’écoute utilisent des décalages et des hauteurs légèrement différents.
- Les effets de la tourelle, du récepteur et du sas utilisent `ATT_Machines`. Leur direction suit la position des appareils. Les sons de capture et de renvoi jouent près du joueur quand l’action réussit.
- La porte coulisse en 1,15 seconde. Le verrouillage mécanique final est calé sur ce mouvement.
- Le réveil, la radio, les deux bornes et le bilan ont chacun un déclenchement distinct. Les sons de l’interface et les dialogues se règlent directement dans `BP_LabHUD`.

Pour tester le mixage dans l’éditeur, garder la fenêtre de jeu active. Le mélangeur d’Unreal peut devenir silencieux en arrière-plan.
