# Lance 02_sinus sur la STM32, récupère le CSV et trace le graphe.
# Usage (depuis le dossier edgelearn) :  .\stm32mp2\experiences\02_sinus\run.ps1 [-NoShow]
param([switch]$NoShow)
$carte  = "root@192.168.137.2"            # STM32MP215F-DK, câble USB-C, partage Internet actif
$opt    = @("-o", "ConnectTimeout=30")      # le ssh de la carte met ~10 s à répondre
$activer = ". /home/root/py/bin/activate"    # Python 3.14 + River
$local  = Split-Path -Parent $PSScriptRoot  # edgelearn\stm32mp2\experiences sur le PC
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$distant = "/home/root/experiences/02_sinus"

Write-Host "1/4 Envoi des scripts..."
scp @opt -r "$local" "${carte}:/home/root/"

Write-Host "2/4 River sur la carte (sinus, 3000 points)..."
ssh @opt $carte "$activer && cd $distant && python test_river_sinus.py"

Write-Host "3/4 Récupération du CSV..."
scp @opt "${carte}:$distant/resultats/resultats_sinus.csv" "$PSScriptRoot\resultats"

Write-Host "4/4 Plot..."
if ($NoShow) { py "$PSScriptRoot\plot_sinus.py" --no-show }
else { py "$PSScriptRoot\plot_sinus.py" }
