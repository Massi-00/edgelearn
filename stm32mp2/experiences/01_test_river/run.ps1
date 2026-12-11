# Lance test_river.py sur la STM32 et enregistre la sortie dans resultats/.
# Usage (depuis le dossier edgelearn) :  .\stm32mp2\experiences\01_test_river\run.ps1
$carte  = "root@192.168.137.2"            # STM32MP215F-DK, câble USB-C, partage Internet actif
$opt    = @("-o", "ConnectTimeout=30")      # le ssh de la carte met ~10 s à répondre
$activer = ". /home/root/py/bin/activate"    # Python 3.14 + River
$local  = Split-Path -Parent $PSScriptRoot  # edgelearn\stm32mp2\experiences sur le PC
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$distant = "/home/root/experiences/01_test_river"

Write-Host "1/2 Envoi des scripts..."
scp @opt -r "$local" "${carte}:/home/root/"

Write-Host "2/2 Test River sur la carte..."
$sortie = ssh @opt $carte "$activer && cd $distant && python test_river.py"
$sortie | Write-Host
$fichier = "$PSScriptRoot\resultats\sortie_test_river.txt"
("Date : " + (Get-Date -Format "yyyy-MM-dd HH:mm")), $sortie | Out-File -Encoding utf8 $fichier
Write-Host "-> $fichier"
