import csv
import matplotlib.pyplot as plt

t, v = [], []
with open("experiences/03_ADC_sinus/resultats/adc.csv") as f:
    for ligne in csv.DictReader(f):
        t.append(float(ligne["t"]))
        v.append(float(ligne["volt"]))

dt = [t[i+1] - t[i] for i in range(len(t) - 1)]
print(f"{len(t)} points, fe moyenne = {1/(sum(dt)/len(dt)):.1f} Hz")

plt.plot(t, v, ".-", markersize=3)
plt.xlabel("Temps [s]")
plt.ylabel("Tension [V]")
plt.title("Sinus GF lu par l'ADC (AN mikroBUS1, AD14)")
plt.grid(True)
plt.savefig("experiences/03_ADC_sinus/resultats/plot_adc.png", dpi=150)
plt.show()