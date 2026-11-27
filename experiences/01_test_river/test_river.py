"""Petit test d'apprentissage incrémental avec River sur la SAMA7G54."""
import time, platform, sys
import numpy as np, scipy, river
from river import datasets, linear_model, preprocessing, metrics, evaluate

print("Python", sys.version.split()[0], platform.machine())
print("numpy", np.__version__, "| scipy", scipy.__version__, "| river", river.__version__)

# Régression linéaire en ligne sur un jeu synthétique y = 3*x1 - 2*x2 + 1 + bruit
rng = np.random.default_rng(0)
model = preprocessing.StandardScaler() | linear_model.LinearRegression()
mae = metrics.MAE()
t0 = time.time()
for i in range(2000):
    x = {"x1": rng.normal(), "x2": rng.normal()}
    y = 3 * x["x1"] - 2 * x["x2"] + 1 + rng.normal(scale=0.1)
    mae.update(y, model.predict_one(x))
    model.learn_one(x, y)
print(f"Régression : {mae}  ({time.time() - t0:.2f} s pour 2000 échantillons)")

# Classification en ligne sur le jeu Phishing fourni avec River
model = preprocessing.StandardScaler() | linear_model.LogisticRegression()
t0 = time.time()
acc = evaluate.progressive_val_score(datasets.Phishing(), model, metrics.Accuracy())
print(f"Classification Phishing : {acc}  ({time.time() - t0:.2f} s)")
