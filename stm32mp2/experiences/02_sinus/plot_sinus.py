"""Trace resultats_sinus.csv : vraie valeur vs prédiction (haut) et erreur glissante (bas).
Usage (sur le PC) : python plot_sinus.py [fichier.csv]  -> affiche le graphe et enregistre resultats/plot_sinus.png"""
import csv, os, sys
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
fichier = args[0] if args else os.path.join(here, "resultats", "resultats_sinus.csv")
T_CHANGEMENT = 15.0  # s, changement de fréquence du sinus

t, vrai, pred, err = [], [], [], []
with open(fichier, newline="", encoding="utf-8") as f:
    for ligne in csv.DictReader(f):
        try:  # ignore les lignes non numériques (en-têtes répétés, texte...)
            ti, v, p, e = (float(ligne[k]) for k in ("t", "vraie_valeur", "prediction", "erreur_glissante"))
        except (TypeError, ValueError, KeyError):
            continue
        t.append(ti); vrai.append(v); pred.append(p); err.append(e)

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(11, 7))
ax1.plot(t, vrai, label="Vraie valeur", linewidth=1.2)
ax1.plot(t, pred, label="Prédiction River", linewidth=1.0, alpha=0.85)
ax1.set_ylabel("Valeur")
ax1.set_title("Apprentissage incrémental d'un sinus sur la STM32MP215F-DK")
ax1.legend(loc="upper right")
ax2.plot(t, err, color="tab:red", linewidth=1.2)
ax2.set_ylabel("Erreur glissante (MAE)")
ax2.set_xlabel("Temps t (s)")
for ax in (ax1, ax2):
    ax.axvline(T_CHANGEMENT, color="gray", linestyle="--", linewidth=1)
    ax.grid(alpha=0.3)
ax1.text(T_CHANGEMENT, ax1.get_ylim()[1], " changement de fréquence", va="top", color="gray")
fig.tight_layout()
sortie = os.path.join(here, "resultats", "plot_sinus.png")
fig.savefig(sortie, dpi=150)
print(f"{len(t)} points tracés, image enregistrée : {sortie}")
if "--no-show" not in sys.argv:
    plt.show()
