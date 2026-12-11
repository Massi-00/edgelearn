import csv
import matplotlib.pyplot as plt
import os
here = os.path.dirname(os.path.abspath(__file__))   # dossier de ce script

t, v = [], []
with open(os.path.join(here, "resultats", "adc.csv")) as f:
    for ligne in csv.DictReader(f):
        t.append(float(ligne["t"]))
        v.append(float(ligne["volt"]))

dt = [t[i+1] - t[i] for i in range(len(t) - 1)]
print(f"{len(t)} points, fe moyenne = {1/(sum(dt)/len(dt)):.1f} Hz")

plt.plot(t, v, ".-", markersize=3)
plt.xlabel("Temps [s]")
plt.ylabel("Tension [V]")
plt.title("Sinus GF lu par l'ADC STM32, (CN12 broche 11, canal 12)")
plt.grid(True)
plt.savefig(os.path.join(here, "resultats", "plot_adc.png"), dpi=150)
plt.show()