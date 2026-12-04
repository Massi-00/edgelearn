$exp = "experiences/03_ADC_sinus"
$distant = "/data/edgelearn/$exp"

Write-Host "1/4 Envoi des scripts..."
scp -r experiences sama7:/data/edgelearn/

Write-Host "2/4 Mesure + detection sur la carte (20 s)... change le GF maintenant !"
ssh sama7 ". /data/py311/activate && cd $distant && python river_anomalie.py"

Write-Host "3/4 Recuperation du CSV..."
scp "sama7:$distant/resultats/river_anomalie.csv" "$exp/resultats/"

Write-Host "4/4 Plot..."
py "$exp/plot_river_anomalie.py"