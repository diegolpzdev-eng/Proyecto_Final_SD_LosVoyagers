# las plantillas tienen la misma funcion entrenar(config, semilla, dir_datos)
from . import cnn, lineal, mlp

PIPELINES = {"lineal": lineal, "mlp": mlp, "cnn": cnn}
