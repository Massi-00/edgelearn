# Installation sur la STM32MP215F-DK

Carte : **STM32MP215F-DK** — 1× Cortex-A35 @ 1,5 GHz (aarch64), 1,8 Gi RAM, carte SD 28 G.
Système : ST OpenSTLinux - Weston 6.0.4 (Yocto « wrynose », `v26.11.06`), noyau 6.18.37.

## 1. Flasher la carte SD (STM32CubeProgrammer)

> **À compléter** : la commande exacte utilisée pour flasher cette carte n'a pas été notée.
> Forme générale de la procédure ST (carte en mode USB/DFU, boot switches sur « USB ») :
>
> ```
> STM32_Programmer_CLI -c port=usb1 -w <dossier_image>/flashlayout_st-image-weston/optee/FlashLayout_sdcard_stm32mp215f-dk-optee.tsv
> ```
>
> Le nom exact du fichier `.tsv` dépend du paquet « Starter Package » téléchargé : vérifier
> dans le dossier `flashlayout_*`. Ensuite remettre les boot switches sur « SD » et redémarrer.

## 2. Réseau (câble USB-C)

La carte crée une carte réseau USB côté Windows (« Ethernet 4 », *UsbNcm Host Device*).
Utilisateur `root`, pas de mot de passe. Le serveur ssh de la carte met ~10 s à répondre
(d'où `-o ConnectTimeout=30`).

| Situation | Adresse de la carte | Internet sur la carte |
|---|---|---|
| Partage de connexion Windows **coupé** | `192.168.7.1` (adresse d'origine ST) | non |
| Partage Wi-Fi → « Ethernet 4 » **actif** | `192.168.137.2` (ajoutée) | oui |

Avec le partage (ICS), Windows force son côté du câble en `192.168.137.1` et `192.168.7.1`
n'est plus joignable. On a donc ajouté à `usb0` une adresse fixe `192.168.137.2/24` avec la
passerelle `192.168.137.1`, en gardant `192.168.7.1`. Le DNS (systemd-resolved, 1.1.1.1 /
8.8.8.8…) marchait déjà.

Activer le partage : `Win+R` → `ncpa.cpl` → clic droit « Wi-Fi » → Propriétés → onglet
Partage → cocher « Autoriser d'autres utilisateurs… » et choisir « Ethernet 4 ».

Persistant (systemd-networkd) : `53-usb-otg.network` (ce dossier) copié dans
`/etc/systemd/network/` (il remplace `/lib/systemd/network/53-usb-otg.network` de ST,
avec en plus les lignes `Address=192.168.137.2/24` et `Gateway=192.168.137.1`).
Pour annuler : `rm /etc/systemd/network/53-usb-otg.network`.

Effet immédiat sans redémarrer :
```sh
ip addr add 192.168.137.2/24 dev usb0
ip route add default via 192.168.137.1 dev usb0
```

Secours si aucune IPv4 ne répond : adresse IPv6 locale du câble,
`ssh -o ConnectTimeout=30 "root@fe80::9cdb:ffff:fefa:e2c9%50"` (`%50` = numéro d'interface de
« Ethernet 4 » sous Windows, voir `Get-NetAdapter`).

## 3. Python + River

Yocto découpe Python en petits paquets : de base il manque pip et des modules standard
(`colorsys`, `venv`, `ensurepip`…), donc `get-pip.py` plante. On passe par apt (dépôt
officiel ST `packages.openstlinux.st.com/7.0`, apt affiche le disclaimer de licence ST) :

```sh
apt-get update
apt-get install python3-pip python3-venv python3-modules
python3 -m venv /home/root/py
/home/root/py/bin/pip install river==0.27.0      # wheels aarch64 PyPI, pas de compilation
```

Tout cela est dans `install_on_board.sh` (ce dossier) (réseau compris). Depuis le dossier `edgelearn`,
partage actif :

```sh
scp stm32mp2/installation/install_on_board.sh stm32mp2/installation/53-usb-otg.network root@192.168.137.2:~
ssh root@192.168.137.2 "sh install_on_board.sh"
```

Activer : `. /home/root/py/bin/activate` — sortir : `deactivate`.
Pas de partition `/data` sur cette carte : venv dans `/home/root/py`, expériences dans
`/home/root/experiences/`.

## 4. Versions installées (2026-12-04)

| | Version |
|---|---|
| Python | 3.14.7 (système) |
| pip (venv) | 26.2.1 |
| river | 0.27.0 |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| narwhals | 2.30.0 |

## 5. ADC : activer le canal 12 (broche 11 de CN12 = PC3) — fait le 2026-12-11

Le device tree de ST n'active que les canaux 0 et 1 de l'ADC1, qui sont **reliés aux lignes CC
du connecteur USB-C CN10** (manuel UM3571 §7.4.2, nœuds `voltage-divider-cc1/cc2` = `iio:device1/2`) :
**ne pas les utiliser**. On a ajouté le canal 12 (PC3, broche 11 de CN12 ; masse broche 9 ;
plan B : broche 33 = PC10 = ADC1_INP5, canal 5).

La carte démarre avec `/boot/stm32mp215f-dk.dtb` (`FDTDIR /` dans extlinux ; vérifié en comparant
avec le device tree en cours `/sys/firmware/fdt`). PC3 était libre et déjà en mode « analog »
(`/sys/kernel/debug/pinctrl/*/pinconf-pins`), pas de pinctrl à ajouter.

```sh
apt-get install dtc                                   # partage Internet actif
cp -p /boot/stm32mp215f-dk.dtb /boot/stm32mp215f-dk.dtb.orig    # sauvegarde
mkdir -p ~/dt && cd ~/dt
dtc -I dtb -O dts -o stm32mp215f-dk.dts /boot/stm32mp215f-dk.dtb
# ajouter channel@12 dans adc@404e0000/adc@0, après channel@1 (voir devicetree/canal12.diff)
dtc -I dts -O dtb -o stm32mp215f-dk-adc12.dtb stm32mp215f-dk-adc12.dts
cp stm32mp215f-dk-adc12.dtb /boot/stm32mp215f-dk.dtb && sync && reboot
```

Ajout (identique en forme aux canaux 0 et 1) :
```
channel@12 {
    reg = <0x0c>;
    st,min-sample-time-ns = <0x64>;
};
```

Résultat : `/sys/bus/iio/devices/iio:device0/in_voltage12_raw` existe ; avec le GF (offset 0,9 V,
1 Vpp) on lit 1117…2923, soit 0,49…1,28 V.
ADC 12 bits, `in_voltage_scale` = 0,4395 mV/pas, VREF+ = 1,82 V (`in_voltage14_input`) →
plage **0…1,8 V**, milieu 0,9 V. Ne jamais dépasser 1,8 V sur la broche.

Revenir à l'original : `cp /boot/stm32mp215f-dk.dtb.orig /boot/stm32mp215f-dk.dtb && sync && reboot`.

Fichiers dans `devicetree/` : `stm32mp215f-dk.dtb` (original ST), `stm32mp215f-dk-adc12.dts`
(version avec canal 12), `canal12.diff`, `fdt_en_cours.dtb` (copié de `/sys/firmware/fdt` avant
la modif), `stm32mp215f-dk-ca35tdcid-ostl.dtb` (variante non utilisée).
