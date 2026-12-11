import time

DEV = "/sys/bus/iio/devices/iio:device0/"
CANAL = 14          # AN mikroBUS1 = AD14
FE = 100            # fréquence d'échantillonnage (Hz)
DUREE = 10          # secondes

scale = float(open(DEV + "in_voltage_scale").read())  # mV par pas
f = open(DEV + f"in_voltage{CANAL}_raw")

periode = 1.0 / FE
donnees = []
t0 = time.monotonic()
prochain = t0

while time.monotonic() - t0 < DUREE:
    f.seek(0)
    raw = int(f.read())
    t = time.monotonic() - t0
    v = raw * scale / 1000.0      # en volts
    donnees.append((t, raw, v))
    print(f"{t:7.3f} s  raw={raw:5d}  {v:.3f} V")
    prochain += periode
    time.sleep(max(0, prochain - time.monotonic()))

with open("resultats/adc.csv", "w") as out:
    out.write("t,raw,volt\n")
    for t, raw, v in donnees:
        out.write(f"{t:.4f},{raw},{v:.4f}\n")

print(f"{len(donnees)} échantillons -> resultats/adc.csv")