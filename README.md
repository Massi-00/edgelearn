# edgelearn

Apprentissage incrémental (River) embarqué sur deux cartes Linux, pour les comparer.
Projet de semestre HEPIA.

| Dossier | Carte | Python sur la carte |
|---|---|---|
| [`sama7/`](sama7/README.md) | **SAMA7G54-EK** (Cortex-A7, armv7l, Buildroot) | 3.11 dans `/data/py311` |
| [`stm32mp2/`](stm32mp2/README.md) | **STM32MP215F-DK** (Cortex-A35, aarch64, OpenSTLinux) | 3.14 + venv `/home/root/py` |

Chaque dossier a la même organisation : `README.md`, `experiences/` (une expérience = un dossier :
code carte, script de tracé PC, `run.ps1`, `resultats/`) et `installation/`.

## Lancer une expérience (PowerShell sur le PC)

```powershell
cd "C:\Users\Juan Jose HM\Desktop\Massi\HEPIA 3\Projet de Bachelor\Claude\edgelearn"
.\sama7\experiences\03_ADC_sinus\run.ps1          # SAMA7  (câble Ethernet, ssh sama7)
.\stm32mp2\experiences\02_sinus\run.ps1           # STM32  (câble USB-C, root@192.168.137.2)
```
Les `run.ps1` marchent depuis n'importe quel dossier (chemins relatifs au script).
Aide-mémoire SAMA7 : `sama7/docs/Commandes_utiles_terminal.txt`.

## Comparaison rapide (`01_test_river`, River 0.27.0)

| | SAMA7G54 | STM32MP215F-DK |
|---|---|---|
| Régression, 2000 échantillons | MAE 0.16, 0,42 s | MAE 0.1626, 0,81–0,84 s |

Pas encore à conditions égales (versions Python/NumPy différentes), voir `stm32mp2/README.md`.
