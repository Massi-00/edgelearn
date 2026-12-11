# edgelearn — partie SAMA7G54

Apprentissage incrémental (River) sur la carte **SAMA7G54-EK** (Cortex-A7, armv7l, Buildroot).
Projet de semestre HEPIA.

## Arborescence

```
sama7/                            (dans le dépôt GitHub Massi-00/edgelearn ; la STM32 est dans ../stm32mp2/)
├── README.md                     ce fichier
├── docs/
│   └── Commandes_utiles_terminal.txt   aide-mémoire : ssh, scp, lancer une expérience, git
├── experiences/                  une expérience = un dossier (code + ses résultats)
│   ├── 01_test_river/
│   │   └── test_river.py         test rapide : régression + classification Phishing avec River
│   └── 02_sinus/
│       ├── test_river_sinus.py   (carte) apprend un sinus qui change de fréquence à t = 15 s
│       ├── plot_sinus.py         (PC) trace les résultats -> resultats/plot_sinus.png
│       └── resultats/
│           ├── resultats_sinus.csv   produit par test_river_sinus.py
│           └── plot_sinus.png        produit par plot_sinus.py
└── installation/                 environnement Python 3.11 de la carte (/data/py311)
    ├── install_on_board.sh       installation complète sur la carte
    ├── fix_execstack.py          retire le flag « pile exécutable » des .so (OpenBLAS)
    ├── urls_debs.txt, urls_wheels.txt, md5s.txt   paquets à télécharger et leurs sommes
    ├── outils_pc/                (PC) resolve_debs.py : dépendances Debian ; build_tar.py : archive hors-ligne
    └── cache/                    (PC, ignoré par git) .deb, .whl et archives téléchargés
```

Sur la carte, le même rangement est dans `/data/edgelearn/experiences/` ; l'environnement Python
reste dans `/data/py311` et les anciens fichiers sont dans `/data/archives`.

**Convention pour une nouvelle expérience** : créer `experiences/NN_nom/` avec le script carte,
éventuellement un script de tracé PC, et un sous-dossier `resultats/` où le script écrit
(chemin relatif au script, pas de chemin `/data/...` en dur).

## Environnement Python sur la carte

Installé de façon persistante sur la partition `/data` de la carte SD (`/dev/mmcblk1p3`, ext4,
montée au démarrage) : Python 3.11.2 (paquets Debian bookworm armhf) + venv avec NumPy 2.2.5,
SciPy 1.14.1, River 0.27.0 (wheels piwheels).

```sh
. /data/py311/activate      # activer
deactivate                  # revenir au Python 3.12 du système
```

## Connexion PC ↔ carte

Câble Ethernet direct entre le PC et la carte. IP fixe de la carte : **169.254.50.2**
(et 192.168.50.2) ; le PC prend automatiquement une adresse 169.254.x, indépendante du Wi-Fi.
Le PC a une clé SSH et un alias `sama7` (`ssh sama7`, `scp ... sama7:...`).
Avec le câble direct la carte n'a pas internet : télécharger sur le PC puis `scp`.
Voir `docs/Commandes_utiles_terminal.txt` pour toutes les commandes.

## Réinstaller l'environnement (si la carte SD est effacée)

Prérequis : `/data` monté (`LABEL=data /data ext4 defaults,noatime 0 2` dans `/etc/fstab`)
et internet sur la carte (câble sur le réseau de l'école).

```sh
mkdir -p /data/py311/src/debs /data/py311/src/wheels
cd /data/py311/src
for f in install_on_board.sh fix_execstack.py urls_debs.txt urls_wheels.txt md5s.txt; do
  wget -O $f https://raw.githubusercontent.com/Massi-00/edgelearn/main/sama7/installation/$f
done
sh install_on_board.sh
```

Le script télécharge les paquets, vérifie leurs sommes MD5, extrait Python 3.11, retire le flag
« pile exécutable » d'OpenBLAS (refusé par la glibc récente), écarte les bibliothèques déjà
fournies par le système, crée le venv et installe NumPy, SciPy et River.
