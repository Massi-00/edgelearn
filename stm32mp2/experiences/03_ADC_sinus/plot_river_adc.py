import csv
import matplotlib.pyplot as plt
import os
here = os.path.dirname(os.path.abspath(__file__))   # dossier de ce script

t, v, tp, p = [], [], [], []
with open(os.path.join(here, "resultats", "river_adc.csv")) as f:
    for l in csv.DictReader(f):
        t.append(float(l["t"])); v.append(float(l["volt"]))
        if l["pred"]:
            tp.append(float(l["t"])); p.append(float(l["pred"]))

err = [abs(a - b) for a, b in zip(v[len(v)-len(p):], p)]
fig, (a1, a2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6))
a1.plot(t, v, label="Mesure ADC")
a1.plot(tp, p, "--", label="Prédiction River")
a1.set_ylabel("Tension [V]"); a1.legend(); a1.grid(True)
a2.plot(tp, err, color="red")
a2.set_ylabel("|Erreur| [V]"); a2.set_xlabel("Temps [s]"); a2.grid(True)
fig.suptitle("River en temps réel sur sinus GF (ADC AD14)")
plt.savefig(os.path.join(here, "resultats", "plot_river_adc.png"), dpi=150)
plt.show()