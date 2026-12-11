# edgelearn — partie STM32MP215F-DK

Apprentissage incrémental (River) sur la carte **STM32MP215F-DK** : 1× Cortex-A35 @ 1,5 GHz
(aarch64), 1,8 Gi RAM, OpenSTLinux 6.0.4 (Yocto « wrynose »), noyau 6.18.
Projet de semestre HEPIA. La partie SAMA7G54 est à côté, dans `../sama7/`, organisée pareil pour comparer les deux cartes.

## Arborescence

```
stm32mp2/                           (dans le dépôt edgelearn, à côté de sama7/)
├── README.md                       ce fichier
├── experiences/                    une expérience = un dossier (code + run.ps1 + resultats/)
│   ├── 01_test_river/
│   │   ├── test_river.py           même script que sur la SAMA7 (régression + Phishing)
│   │   ├── run.ps1                 (PC) lance le test sur la carte -> resultats/sortie_test_river.txt
│   │   └── resultats/
│   ├── 02_sinus/
│   │   ├── test_river_sinus.py     (carte) sinus qui change de fréquence à t = 15 s
│   │   ├── plot_sinus.py           (PC) tracé -> resultats/plot_sinus.png
│   │   ├── run.ps1                 (PC) envoi + exécution + récupération du CSV + plot
│   │   └── resultats/
│   └── 03_ADC_sinus/               ADC canal 12 (broche 11 de CN12) — scripts à écrire
│       ├── run.ps1                 (PC) lance un script ADC, récupère son CSV, plot optionnel
│       └── resultats/
└── installation/
    ├── installation_stm32mp2.md    réseau, Python/River, device tree (canal ADC 12)
    ├── install_on_board.sh         installation complète sur la carte (réseau + apt + venv + River)
    ├── 53-usb-otg.network          config réseau persistante (/etc/systemd/network/)
    └── devicetree/                 .dtb d'origine, .dts avec canal 12, diff
```

Sur la carte, le même rangement est dans `/home/root/experiences/` (les `run.ps1` y copient
`stm32mp2/experiences/`) ; l'environnement Python est dans `/home/root/py`.

## Connexion PC ↔ carte

Câble **USB-C** (carte réseau USB « Ethernet 4 » côté Windows). Utilisateur `root`, pas de mot de
passe, le ssh met ~10 s à répondre. Le câble Ethernet RJ45 (CN11) ne sert pas.

| Situation | Commande | Internet sur la carte |
|---|---|---|
| Partage Wi-Fi → « Ethernet 4 » actif | `ssh -o ConnectTimeout=30 root@192.168.137.2` | oui (pas de ping sur eduroam, tester avec `wget`) |
| Partage coupé | `ssh -o ConnectTimeout=30 root@192.168.7.1` | non |

Partage : `Win+R` → `ncpa.cpl` → clic droit « Wi-Fi » → Propriétés → Partage → cocher et choisir
« Ethernet 4 ». S'il ne marche plus après avoir rebranché le câble : décocher, valider, recocher.
Internet n'est utile que pour `apt-get` / `pip`.

## Environnement Python

Python 3.14.7 du système + `apt-get install python3-pip python3-venv python3-modules` + venv
`/home/root/py` : River 0.27.0, NumPy 2.5.5, SciPy 1.18.1, narwhals 2.30.0.

```sh
. /home/root/py/bin/activate    # activer (sur la carte)
deactivate
```

## Lancer une expérience (PowerShell sur le PC, depuis le dossier edgelearn)

```powershell
cd "C:\Users\Juan Jose HM\Desktop\Massi\HEPIA 3\Projet de Bachelor\Claude\edgelearn"
```

```powershell
.\stm32mp2\experiences\01_test_river\run.ps1
.\stm32mp2\experiences\02_sinus\run.ps1
.\stm32mp2\experiences\03_ADC_sinus\run.ps1 -Script lire_adc.py -Csv adc.csv [-Plot plot_adc.py]
```
(Si PowerShell refuse : `powershell -ExecutionPolicy Bypass -File <script> ...`.)

## ADC

Canal **12** = PC3 = **broche 11 de CN12**, masse **broche 9** (canal ajouté au device tree,
voir `installation/installation_stm32mp2.md` §5). Ne pas utiliser les canaux 0 et 1 (lignes CC de l'USB-C).

```
/sys/bus/iio/devices/iio:device0/in_voltage12_raw    valeur 0…4095
/sys/bus/iio/devices/iio:device0/in_voltage_scale    0,4395 mV par pas
```
Plage 0…1,8 V (VREF+ = 1,82 V), milieu 0,9 V. Tension (V) = raw × scale / 1000.

## Résultats

| Test | STM32MP215F-DK | SAMA7G54 |
|---|---|---|
| `01_test_river` régression, 2000 éch. | MAE 0.1626, **0,81–0,84 s** | MAE 0.16, 0,42 s |
| `01_test_river` Phishing | 89,28 %, 1,0 s | — |
| `02_sinus` 3000 points | même courbe et même erreur que la SAMA7, 1,3–1,4 s | — |

Même précision ; ~2× plus lent sur la STM32 pour la régression. Pas encore à conditions égales
(Python 3.14 / NumPy 2.5 ici, Python 3.11 / NumPy 2.2 sur la SAMA7) : à confirmer par un benchmark.
