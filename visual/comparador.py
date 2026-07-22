"""Comparación pixel a pixel entre versiones, con diferencias resaltadas en rojo."""
import os
from dataclasses import dataclass

from PIL import Image, ImageChops, ImageDraw

from visual import config


@dataclass
class ResultadoComparacion:
    pagina: str
    porcentaje_diferencia: float
    imagen_diff: str
    supera_umbral: bool


def _igualar_tamanios(a, b):
    ancho = min(a.width, b.width)
    alto = min(a.height, b.height)
    return a.crop((0, 0, ancho, alto)), b.crop((0, 0, ancho, alto))


def comparar_pagina(pagina, ruta_base, ruta_candidata):
    """Compara dos capturas y genera una imagen con las diferencias marcadas."""
    base = Image.open(ruta_base).convert("RGB")
    candidata = Image.open(ruta_candidata).convert("RGB")
    base, candidata = _igualar_tamanios(base, candidata)

    diferencia = ImageChops.difference(base, candidata)
    # Máscara binaria: píxeles cuya diferencia supera el umbral
    mascara = diferencia.convert("L").point(
        lambda v: 255 if v > config.UMBRAL_PIXEL else 0
    )

    pixeles_cambiados = sum(1 for v in mascara.getdata() if v)
    total = mascara.width * mascara.height
    porcentaje = round(pixeles_cambiados * 100.0 / total, 3)

    # Marca en rojo las zonas cambiadas sobre la versión candidata
    marcada = candidata.copy()
    rojo = Image.new("RGB", marcada.size, (220, 30, 30))
    marcada = Image.composite(rojo, marcada, mascara)
    if bbox := mascara.getbbox():
        ImageDraw.Draw(marcada).rectangle(bbox, outline=(220, 30, 30), width=4)

    os.makedirs(os.path.join(config.DIR_CAPTURAS, "diff"), exist_ok=True)
    ruta_diff = os.path.join(config.DIR_CAPTURAS, "diff", f"{pagina}.png")
    marcada.save(ruta_diff)

    return ResultadoComparacion(
        pagina=pagina,
        porcentaje_diferencia=porcentaje,
        imagen_diff=ruta_diff,
        supera_umbral=porcentaje > config.UMBRAL_PORCENTAJE,
    )
