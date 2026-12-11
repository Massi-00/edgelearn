# Lance un script ADC sur la STM32, récupère son CSV et (si présent) lance le plot sur le PC.
# Usage (depuis le dossier edgelearn) :  .\stm32mp2\experiences\03_ADC_sinus\run.ps1 -Script river_adc.py -Csv river_adc.csv [-Plot plot_river_adc.py]
# Le script carte doit écrire son CSV dans resultats/ (chemin relatif à son dossier).
param(
    [Parameter(Mandatory)][string]$Script,   # script à lancer sur la carte (ex. lire_adc.py)
    [Parameter(Mandatory)][string]$Csv,      # CSV produit dans resultats/ (ex. adc.csv)
    [string]$Plot                            # script de tracé à lancer sur le PC (optionnel)
)
$carte  = "root@192.168.137.2"            # STM32MP215F-DK, câble USB-C, partage Internet actif
$opt    = @("-o", "ConnectTimeout=30")      # le ssh de la carte met ~10 s à répondre
$activer = ". /home/root/py/bin/activate"    # Python 3.14 + River
$local  = Split-Path -Parent $PSScriptRoot  # edgelearn\stm32mp2\experiences sur le PC
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$distant = "/home/root/experiences/03_ADC_sinus"

Write-Host "1/4 Envoi des scripts..."
scp @opt -r "$local" "${carte}:/home/root/"

Write-Host "2/4 $Script sur la carte..."
ssh @opt $carte "$activer && cd $distant && mkdir -p resultats && python $Script"

Write-Host "3/4 Récupération de $Csv..."
scp @opt "${carte}:$distant/resultats/$Csv" "$PSScriptRoot\resultats"

$fichier = Join-Path $PSScriptRoot "resultats\$Csv"
if ($Plot) { Write-Host "4/4 Plot..."; py (Join-Path $PSScriptRoot $Plot) $fichier }
else { Write-Host "4/4 (pas de plot demandé) -> $fichier" }
