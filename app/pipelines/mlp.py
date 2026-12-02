# MLP con scikit-learn
import time

import numpy as np
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

from . import datos


def entrenar(config, semilla, dir_datos, avance=None, checkpoint=None):
    t0 = time.perf_counter()
    d = datos.tabla(dir_datos, config["objetivo"])
    Xtr, ytr = d["train"]

    sx = StandardScaler().fit(Xtr)
    sy = StandardScaler().fit(ytr.reshape(-1, 1))
    modelo = MLPRegressor(hidden_layer_sizes=tuple(config["capas"]), learning_rate_init=config["lr"],
                          batch_size=config["lote"], max_iter=config["epocas"], random_state=semilla)
    modelo.fit(sx.transform(Xtr), sy.transform(ytr.reshape(-1, 1)).ravel())
    # TODO: checkpoints cada ciertas epocas

    metricas = {}
    for split in ("train", "val", "test"):
        X, y = d[split]
        p = modelo.predict(sx.transform(X))
        metricas[f"rmse_{split}"] = float(np.sqrt(mean_squared_error(y, p)))
        metricas[f"r2_{split}"] = float(r2_score(y, p))
    metricas["tiempo_entrenamiento"] = round(time.perf_counter() - t0, 3)
    return metricas, modelo
