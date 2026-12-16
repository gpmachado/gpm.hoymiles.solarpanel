Surveillez vos micro-onduleurs Hoymiles sur votre réseau local — sans compte cloud, sans dépendance à Internet.

L'app se connecte directement à la DTU Hoymiles sur le port TCP 10081, grâce à la bibliothèque open source hoymiles-wifi, et la lit toutes les 60 secondes (réglable, minimum 35 s).

MATÉRIEL PRIS EN CHARGE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (chiffrée) et DTU-W100
- Micro-onduleurs de la série HMS reliés à l'une de ces DTU
- Onduleurs hybrides (HYT / HYS) : expérimental
- Non pris en charge : la passerelle HiOne / DTS-WL-G3 (pas de protocole local)

DONNÉES DISPONIBLES
- Puissance, tension, courant, fréquence AC et température
- Puissance, tension et courant par panneau, avec énergie du jour par panneau en option
- Énergie du jour et totale
- Rapport de puissance (%) optionnel à partir d'une puissance nominale
- État de charge et puissance de la batterie (systèmes hybrides)
- Avertissements du jour : combien d'avertissements l'onduleur a enregistrés aujourd'hui

HOMEY ENERGY
L'énergie totale alimente Homey Energy comme production solaire et ne baisse jamais à cause d'une mauvaise lecture de la DTU.

FLOWS
Déclencheurs pour le début/la fin de la production solaire, les données du jour mises à jour, les données de l'onduleur mises à jour et un panneau qui ne produit plus, ainsi qu'une condition pour la production active.

INSTALLATION
1. Ajoutez un nouvel appareil et choisissez Hoymiles DTU
2. Saisissez l'adresse IP de la DTU ou laissez l'app analyser votre réseau
3. Le nombre de panneaux, le type d'onduleur et le chiffrement sont détectés automatiquement

PRÉREQUIS
- Homey Pro (firmware 13.0 ou plus récent)
- DTU Hoymiles sur le même réseau local, port TCP 10081 accessible depuis Homey
- Une adresse IP fixe pour la DTU (statique ou réservée dans le DHCP) est recommandée

Non affilié à Hoymiles. Basé sur hoymiles-wifi (licence MIT).
