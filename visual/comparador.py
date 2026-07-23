"""Comparación entre versiones: diff de píxeles + diff estructural de CSS."""
import os
from dataclasses import dataclass, field

from PIL import Image, ImageChops, ImageDraw

from visual import config


@dataclass
class ResultadoComparacion:
    pagina: str
    porcentaje_diferencia: float
    imagen_diff: str
    supera_umbral: bool
    diferencias_css: list = field(default_factory=list)


def _igualar_tamanios(a, b):
    ancho = min(a.width, b.width)
    alto = min(a.height, b.height)
    return a.crop((0, 0, ancho, alto)), b.crop((0, 0, ancho, alto))


def comparar_pixeles(pagina, ruta_base, ruta_candidata):
    """Compara dos capturas pixel a pixel y genera una imagen con las diferencias marcadas."""
    base = Image.open(ruta_base).convert("RGB")
    candidata = Image.open(ruta_candidata).convert("RGB")
    base, candidata = _igualar_tamanios(base, candidata)

    diferencia = ImageChops.difference(base, candidata)
    mascara = diferencia.convert("L").point(
        lambda v: 255 if v > config.UMBRAL_PIXEL else 0
    )

    pixeles_cambiados = sum(1 for v in mascara.getdata() if v)
    total = mascara.width * mascara.height
    porcentaje = round(pixeles_cambiados * 100.0 / total, 3)

    # Conserva los colores originales de la captura: solo se dibuja un
    # recuadro rojo alrededor de la zona donde hay diferencias, sin pintar
    # los píxeles por encima (a diferencia de un overlay de máscara sólida).
    marcada = candidata.copy()
    if bbox := mascara.getbbox():
        trazo = ImageDraw.Draw(marcada)
        margen = 6
        caja = (
            max(0, bbox[0] - margen), max(0, bbox[1] - margen),
            min(marcada.width, bbox[2] + margen), min(marcada.height, bbox[3] + margen),
        )
        for grosor in range(4):
            trazo.rectangle(
                (caja[0] - grosor, caja[1] - grosor, caja[2] + grosor, caja[3] + grosor),
                outline=(220, 30, 30),
            )

    os.makedirs(os.path.join(config.DIR_CAPTURAS, "diff"), exist_ok=True)
    ruta_diff = os.path.join(config.DIR_CAPTURAS, "diff", f"{pagina}.png")
    marcada.save(ruta_diff)

    return porcentaje, ruta_diff


def comparar_estilos(pagina, estilos_base, estilos_candidata):
    """Compara las propiedades CSS computadas y la posición de cada elemento inspeccionado.

    Devuelve una lista de diferencias estructurales, cada una con la posición del
    elemento en la versión candidata (para poder resaltarla sobre la imagen).
    """
    etiquetas = config.ELEMENTOS_A_INSPECCIONAR.get(pagina, {})
    diferencias = []

    for selector, etiqueta in etiquetas.items():
        en_base = estilos_base.get(selector)
        en_candidata = estilos_candidata.get(selector)

        if en_base and not en_candidata:
            diferencias.append({
                "tipo": "ausente", "elemento": etiqueta,
                "descripcion": "El elemento no se encontró en la versión candidata",
                "rect": {},
            })
            continue
        if not en_base or not en_candidata:
            continue

        rect = en_candidata["rect"]
        for prop in config.PROPIEDADES_CSS:
            valor_base = en_base["props"].get(prop)
            valor_candidata = en_candidata["props"].get(prop)
            if valor_base != valor_candidata:
                diferencias.append({
                    "tipo": "cambio_css", "elemento": etiqueta, "propiedad": prop,
                    "base": valor_base, "candidata": valor_candidata, "rect": rect,
                })

    return diferencias


def comparar_pagina(pagina, captura_base, captura_candidata):
    porcentaje, ruta_diff = comparar_pixeles(
        pagina, captura_base["screenshot"], captura_candidata["screenshot"]
    )
    diferencias_css = comparar_estilos(
        pagina, captura_base["estilos"], captura_candidata["estilos"]
    )
    return ResultadoComparacion(
        pagina=pagina,
        porcentaje_diferencia=porcentaje,
        imagen_diff=ruta_diff,
        supera_umbral=porcentaje > config.UMBRAL_PORCENTAJE,
        diferencias_css=diferencias_css,
    )
