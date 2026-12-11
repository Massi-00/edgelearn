import csv
import matplotlib.pyplot as plt
import os
here = os.path.dirname(os.path.abspath(__file__))   # dossier de ce script

t, v, tp, p, el, tc = [], [], [], [], [], []
ta, va, tad, vad = [], [], [], []
with open(os.path.join(here, "resultats", "river_anomalie.csv")) as f:
    for l in csv.DictReader(f):
        ti, vi = float(l["t"]), float(l["volt"])
        t.append(ti); v.append(vi)
        if l["pred"]:
            tp.append(ti); p.append(float(l["pred"])); el.append(float(l["err_lisse"]))
        if l["etat"] == "1": ta.append(ti); va.append(vi)
        if l["etat"] == "2": tad.append(ti); vad.append(vi)
        if l["chg"] == "1": tc.append(ti)

fig, (a1, a2) = plt.subplots(2, 1, sharex=True, figsize=(11, 6))
a1.plot(t, v, label="Mesure ADC")
a1.plot(tp, p, "--", label="Prédiction River")
a1.scatter(ta, va, color="red", s=10, zorder=3, label="Anomalie")
a1.scatter(tad, vad, color="orange", s=10, zorder=3, label="Adaptation")
a2.plot(tp, el, color="gray", label="Erreur lissée")
a2.axhline(0.15, color="red", ls=":", label="Seuil")
for x in tc:
    for a in (a1, a2):
        a.axvline(x, color="purple", alpha=0.6)
a1.set_ylabel("Tension [V]"); a1.legend(loc="upper right"); a1.grid(True)
a2.set_ylabel("Erreur lissée [V]"); a2.set_xlabel("Temps [s]"); a2.legend(); a2.grid(True)
fig.suptitle("Anomalie (rouge), adaptation (orange), changement de régime ADWIN (violet)")
plt.savefig(os.path.join(here, "resultats", "plot_river_anomalie.png"), dpi=150)
plt.show()