import time
from collections import deque
from river import linear_model, optim, metrics, drift, stats, utils

DEV = "/sys/bus/iio/devices/iio:device0/"
CANAL, FE, DUREE, NLAGS = 12, 100, 20, 5
VREF = 1.8
SEUIL = 0.10        # V
MILIEU = VREF / 2
FENETRE = 10        # échantillons pour le lissage (0,1 s)
MAX_ANOM = 20       # au-delà de 0,2 s au-dessus du seuil -> nouveau régime
WARMUP = 2.0

def norm(v): return (v - MILIEU) / MILIEU
def denorm(y): return y * MILIEU + MILIEU

scale = float(open(DEV + "in_voltage_scale").read())
f = open(DEV + f"in_voltage{CANAL}_raw")

modele = linear_model.LinearRegression(optimizer=optim.SGD(0.05), clip_gradient=1.0)
err_lisse = utils.Rolling(stats.Mean(), window_size=FENETRE)
adwin = drift.ADWIN()
mae = metrics.MAE()
lags = deque(maxlen=NLAGS)
lignes, evenements = [], []
consec, etat = 0, "NORMAL"

periode = 1.0 / FE

ETAPES = [(5, ">>> PASSE A 10 Hz"),
          (10, ">>> GLITCH : OFF/ON tres vite"),
          (14, ">>> COUPE LA SORTIE"),
          (17, ">>> REMETS LA SORTIE")]
etape = 0
print("GO (5 Hz)", flush=True)

t0 = time.monotonic()
prochain = t0
while time.monotonic() - t0 < DUREE:
    f.seek(0)
    v = int(f.read()) * scale / 1000.0
    t = time.monotonic() - t0

    if etape < len(ETAPES) and t >= ETAPES[etape][0]:
        print(ETAPES[etape][1], flush=True)
        etape += 1

    pred, el, code, chg = None, None, 0, 0

    if len(lags) == NLAGS:
        x = {f"lag{i}": norm(lags[-1 - i]) for i in range(NLAGS)}
        pred = min(max(denorm(modele.predict_one(x)), 0.0), VREF)
        err = abs(v - pred)
        mae.update(v, pred)
        err_lisse.update(err)
        el = err_lisse.get()

        # --- Décision : 3 états ---
        consec = consec + 1 if (t > WARMUP and el > SEUIL) else 0
        if consec == 0:
            nouvel = "NORMAL"
        elif consec <= MAX_ANOM:
            nouvel = "ANOMALIE"
        else:
            nouvel = "ADAPTATION"
        if nouvel != etat:
            evenements.append(f"{t:7.3f} s  {etat} -> {nouvel}  (err lissée {el:.2f} V)")
            etat = nouvel
        code = {"NORMAL": 0, "ANOMALIE": 1, "ADAPTATION": 2}[etat]

        # --- Apprentissage : pas pendant une anomalie courte ---
        if etat != "ANOMALIE":
            modele.learn_one(x, norm(v))

        # --- Changement de régime (ADWIN) ---
        adwin.update(err)
        if t > WARMUP and adwin.drift_detected:
            chg = 1
            evenements.append(f"{t:7.3f} s  ADWIN : changement de régime")

    lags.append(v)
    lignes.append((t, v, pred, el, code, chg))
    prochain += periode
    time.sleep(max(0, prochain - time.monotonic()))

with open("resultats/river_anomalie.csv", "w") as out:
    out.write("t,volt,pred,err_lisse,etat,chg\n")
    for t, v, p, el, c, ch in lignes:
        ps = "" if p is None else f"{p:.4f}"
        es = "" if el is None else f"{el:.4f}"
        out.write(f"{t:.4f},{v:.4f},{ps},{es},{c},{ch}\n")

print("\n".join(evenements) if evenements else "Aucun événement")
print(f"MAE = {mae.get():.4f} V, {len(lignes)} échantillons")