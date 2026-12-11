#!/bin/sh
# Installation de Python + River sur la STM32MP215F-DK (OpenSTLinux 6.0.4, Python 3.14).
# A lancer sur la carte, en root, avec internet (partage de connexion Windows actif).
# Voir stm32mp2/installation/installation_stm32mp2.md. Depuis le dossier edgelearn, sur le PC :
#   scp stm32mp2/installation/install_on_board.sh stm32mp2/installation/53-usb-otg.network root@192.168.137.2:~
#   ssh root@192.168.137.2 "sh install_on_board.sh"
set -e

# 1) Reseau : adresse 192.168.137.2 + passerelle 192.168.137.1 (PC avec ICS), en plus de 192.168.7.1.
#    Persistant (systemd-networkd). Pour annuler : rm /etc/systemd/network/53-usb-otg.network
if [ -f 53-usb-otg.network ]; then
    cp 53-usb-otg.network /etc/systemd/network/53-usb-otg.network
fi
#    Effet immediat sans redemarrer (ignore les erreurs si deja fait) :
ip addr add 192.168.137.2/24 dev usb0 2>/dev/null || true
ip route add default via 192.168.137.1 dev usb0 2>/dev/null || true

# 2) pip, venv et tous les modules standard de Python (Yocto decoupe Python en petits paquets :
#    sans python3-modules il manque p.ex. colorsys, venv, ensurepip).
#    Depot officiel ST. apt affiche le disclaimer ST (/etc/apt/disclaimer).
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3-pip python3-venv python3-modules

# 3) Environnement Python dedie + River (meme version que sur la SAMA7).
#    Tout vient en wheels aarch64 precompilees depuis PyPI (pas de compilation).
python3 -m venv /home/root/py
/home/root/py/bin/pip install --only-binary=:all: river==0.27.0

/home/root/py/bin/python -c "import river, numpy, scipy; print('river', river.__version__, '| numpy', numpy.__version__, '| scipy', scipy.__version__)"
echo "OK. Activer avec : source /home/root/py/bin/activate"
