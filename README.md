# edgelearn

Apprentissage incrémental (River) sur la carte **SAMA7G54-EK** (Cortex-A7, armv7l, Buildroot).
Projet de semestre HEPIA.

## Environnement Python sur la carte

L'environnement est installé de façon persistante sur la partition `/data` de la carte SD
(`/dev/mmcblk1p3`, ext4, montée automatiquement au démarrage) :

- Python 3.11.2 (paquets Debian bookworm armhf), dans `/data/py311/root`
- venv avec NumPy 2.2.5, SciPy 1.14.1, River 0.27.0 (wheels piwheels), dans `/data/py311/venv`

### Activer l'environnement

```sh
. /data/py311/activate
python --version        # Python 3.11.2
```

Pour revenir au Python 3.12 du système : `deactivate`.

### Récupérer et lancer un script depuis ce dépôt

La carte a besoin d'internet (câble Ethernet sur le réseau de l'école) :

```sh
cd /data
wget -O test_river.py https://raw.githubusercontent.com/Massi-00/edgelearn/main/test_river.py
. /data/py311/activate
python test_river.py
```

Même principe pour n'importe quel fichier du dépôt :
`https://raw.githubusercontent.com/Massi-00/edgelearn/main/<chemin/du/fichier>`.

## Réinstaller l'environnement (si la carte SD est effacée)

Prérequis : `/data` monté (`LABEL=data /data ext4 defaults,noatime 0 2` dans `/etc/fstab`) et internet sur la carte.

```sh
mkdir -p /data/py311/src/debs /data/py311/src/wheels
cd /data/py311/src
for f in install_on_board.sh fix_execstack.py urls_debs.txt urls_wheels.txt md5s.txt; do
  wget -O $f https://raw.githubusercontent.com/Massi-00/edgelearn/main/$f
done
sh install_on_board.sh
```

Le script télécharge les paquets, vérifie leurs sommes MD5, extrait Python 3.11, retire le flag
« pile exécutable » d'OpenBLAS (refusé par la glibc récente), crée le venv et installe NumPy, SciPy et River.

## Fichiers

| Fichier | Rôle |
|---|---|
| `install_on_board.sh` | installation complète sur la carte dans `/data/py311` |
| `fix_execstack.py` | retire le flag PT_GNU_STACK exécutable des `.so` |
| `urls_debs.txt`, `urls_wheels.txt`, `md5s.txt` | paquets à télécharger et leurs sommes |
| `test_river.py` | test rapide : régression et classification en ligne avec River |
| `resolve_debs.py`, `build_tar.py` | outils côté PC (résolution des dépendances Debian, archive hors-ligne) |
