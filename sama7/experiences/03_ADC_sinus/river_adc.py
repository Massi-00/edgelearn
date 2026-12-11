import time
from collections import deque
from river import linear_model, optim, metrics

DEV = "/sys/bus/iio/devices/iio:device0/"
CANAL, FE, DUREE, NLAGS = 14, 100, 10, 5
VREF = 2.5                       # NOUVEAU : plage physique de l'ADC (V)
MILIEU = VREF / 2

def norm(v):                     # NOUVEAU : échelle fixe 0..2,5 V -> -1..+1
    return (v - MILIEU) / MILIEU

def denorm(y):
    return y * MILIEU + MILIEU

scale = float(open(DEV + "in_voltage_scale").read())
f = open(DEV + f"in_voltage{CANAL}_raw")

# NOUVEAU : plus de StandardScaler, gradient limité
modele = linear_model.LinearRegression(
    optimizer=optim.SGD(0.05), clip_gradient=1.0)
mae = metrics.MAE()
lags = deque(maxlen=NLAGS)
lignes = []
t_calc = 0.0

periode = 1.0 / FE
t0 = time.monotonic()
prochain = t0
while time.monotonic() - t0 < DUREE:
    f.seek(0)
    v = int(f.read()) * scale / 1000.0
    t = time.monotonic() - t0

    pred = None
    if len(lags) == NLAGS:
        c0 = time.perf_counter()
        x = {f"lag{i}": norm(lags[-1 - i]) for i in range(NLAGS)}
        pred = denorm(modele.predict_one(x))
        pred = min(max(pred, 0.0), VREF)      # NOUVEAU : borne physique
        modele.learn_one(x, norm(v))
        t_calc += time.perf_counter() - c0
        mae.update(v, pred)
    lags.append(v)
    lignes.append((t, v, pred))

    prochain += periode
    time.sleep(max(0, prochain - time.monotonic()))

with open("resultats/river_adc.csv", "w") as out:
    out.write("t,volt,pred\n")
    for t, v, p in lignes:
        out.write(f"{t:.4f},{v:.4f},{'' if p is None else f'{p:.4f}'}\n")

n = len(lignes)
print(f"{n} échantillons, fe réelle = {n/DUREE:.1f} Hz")
print(f"MAE = {mae.get():.4f} V")
print(f"Temps River moyen = {1000*t_calc/max(1, n-NLAGS):.3f} ms/échantillon")