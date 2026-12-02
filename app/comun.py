# cosas que usan el coordinador, los nodos y el cliente
import hashlib
import json
import os

MODELOS = ("lineal", "mlp", "cnn")

# valores por defecto de cada modelo
DEFAULTS = {
    "lineal": {"tipo": "ridge", "alpha": 1.0, "normalizar": True, "objetivo": "num_lidar_pts"},
    "mlp": {"capas": [64, 32], "lr": 0.001, "epocas": 30, "lote": 64,
            "normalizar": True, "objetivo": "num_lidar_pts"},
    "cnn": {"filtros": 16, "lr": 0.001, "epocas": 10, "tam_img": 64},
}


class ErrorConfig(Exception):
    pass


def normalizar_config(modelo, config):
    # revisa el modelo y le pone los defaults a la config
    if modelo not in MODELOS:
        raise ErrorConfig(f"modelo {modelo} no soportado")
    c = dict(DEFAULTS[modelo])
    c.update(config)
    return c


def calcular_job_id(modelo, config, version_datos, semilla):
    # el job_id es un hash de todo, asi el mismo trabajo tiene el mismo id
    texto = json.dumps({"modelo": modelo, "config": config, "datos": version_datos, "semilla": semilla})
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def leer_version_datos(dir_datos):
    try:
        with open(os.path.join(dir_datos, "version.txt")) as f:
            return f.read().strip()
    except OSError:
        return "sin-datos"
