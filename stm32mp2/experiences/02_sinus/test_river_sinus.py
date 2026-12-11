# test_river_sinus.py : le modele apprend a predire un sinus qui change de frequence
import math, csv, time, os
from river import linear_model, optim, metrics, utils

FS = 100            # frequence d'echantillonnage : 100 points par seconde
F1, F2 = 2, 5       # frequence du sinus avant / apres le changement (Hz)
N = 3000            # nombre total de points (30 s)
CHANGE = 1500       # le changement de frequence a lieu au point 1500 (t = 15 s)
N_LAGS = 5          # le modele voit les 5 dernieres valeurs

model = linear_model.LinearRegression(optimizer=optim.SGD(0.05))
erreur = utils.Rolling(metrics.MAE, window_size=100)  # erreur moyenne sur les 100 derniers points
historique = []
phase = 0.0
debut = time.time()

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultats", "resultats_sinus.csv")
os.makedirs(os.path.dirname(SORTIE), exist_ok=True)

with open(SORTIE, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["t", "frequence", "vraie_valeur", "prediction", "erreur_glissante"])
    for i in range(N):
        freq = F1 if i < CHANGE else F2
        phase += 2 * math.pi * freq / FS
        y = math.sin(phase)                      # la vraie valeur du signal

        if len(historique) == N_LAGS:
            x = {f"lag{k+1}": historique[-(k+1)] for k in range(N_LAGS)}
            y_pred = model.predict_one(x)        # 1. le modele devine
            erreur.update(y, y_pred)             # 2. on mesure l'erreur
            model.learn_one(x, y)                # 3. il apprend la vraie valeur
            w.writerow([i / FS, freq, round(y, 4), round(y_pred, 4), round(erreur.get(), 4)])

        historique = (historique + [y])[-N_LAGS:]
        if i == CHANGE - 1:
            print(f"Avant changement : erreur = {erreur.get():.4f}")

print(f"Fin : erreur = {erreur.get():.4f}")
print(f"{N} points en {time.time() - debut:.2f} s -> {SORTIE}")