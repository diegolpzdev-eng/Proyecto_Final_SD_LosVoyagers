# CNN con pytorch para clasificar los recortes (vehiculo, peaton, otros)
import torch
from torch import nn

from . import datos


class Red(nn.Module):
    def __init__(self, filtros, tam_img):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(3, filtros, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(filtros, filtros * 2, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        )
        self.salida = nn.Linear(filtros * 2 * (tam_img // 4) ** 2, 3)

    def forward(self, x):
        return self.salida(self.conv(x).flatten(1))


def entrenar(config, semilla, dir_datos, avance=None, checkpoint=None):
    torch.manual_seed(semilla)
    d = datos.recortes(dir_datos)
    red = Red(config["filtros"], config["tam_img"])
    # TODO: cambiar el tamaño de las imagenes segun tam_img, entrenar y sacar exactitud
    raise NotImplementedError("la cnn todavia no esta terminada")
