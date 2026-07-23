"""Comparación entre versiones: diferencias detectadas por elemento (div), no
sobre la imagen entera. Para cada elemento inspeccionado (config.ELEMENTOS_A_INSPECCIONAR)
se revisa si su región tiene píxeles distintos y/o propiedades CSS computadas
distintas, y solo esos elementos concretos se marcan con un recuadro rojo
numerado sobre la captura.
"""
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


def _rect_valido(rect):
    return bool(rect) and rect.get("w", 0) > 0 and rect.get("h", 0) > 0


def _caja_desde_rect(rect, ancho_max, alto_max):
    x0 = max(0, int(rect["x"]))
    y0 = max(0, int(rect["y"]))
    x1 = min(ancho_max, int(rect["x"] + rect["w"]))
    y1 = min(alto_max, int(rect["y"] + rect["h"]))
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def comparar_pixeles(ruta_base, ruta_candidata):
    """Compara dos capturas pixel a pixel. Devuelve la imagen candidata (para
    dibujar sobre ella), la máscara de píxeles distintos y el % total de la página.
    """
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

    return candidata, mascara, porcentaje


def comparar_elementos(pagina, mascara, estilos_base, estilos_candidata):
    """Compara cada elemento inspeccionado entre versiones: propiedades CSS
    computadas y si su región concreta de la imagen contiene píxeles distintos.
    Así la diferencia queda asociada a un div/elemento real de la página, en
    lugar de un único recuadro genérico sobre todo lo que cambió en pantalla.
    """
    etiquetas = config.ELEMENTOS_A_INSPECCIONAR.get(pagina, {})
    diferencias = []

    for selector, etiqueta in etiquetas.items():
        en_base = estilos_base.get(selector)
        en_candidata = estilos_candidata.get(selector)

        if en_base and not en_candidata:
            diferencias.append({
                "tipo": "ausente", "elemento": etiqueta, "selector": selector,
                "descripcion": "El elemento no se encontró en la versión candidata",
                "rect": None, "cambios_css": [],
            })
            continue
        if not en_base or not en_candidata:
            continue

        cambios_css = []
        for prop in config.PROPIEDADES_CSS:
            valor_base = en_base["props"].get(prop)
            valor_candidata = en_candidata["props"].get(prop)
            if valor_base != valor_candidata:
                cambios_css.append({"propiedad": prop, "base": valor_base, "candidata": valor_candidata})

        rect = en_candidata["rect"]
        cambio_visual = False
        if _rect_valido(rect):
            caja = _caja_desde_rect(rect, mascara.width, mascara.height)
            if caja:
                cambio_visual = mascara.crop(caja).getbbox() is not None

        if cambios_css or cambio_visual:
            diferencias.append({
                "tipo": "cambio_css" if cambios_css else "visual",
                "elemento": etiqueta, "selector": selector,
                "rect": rect if _rect_valido(rect) else None,
                "cambios_css": cambios_css,
            })

    return diferencias


def marcar_diferencias(candidata, diferencias):
    """Dibuja un recuadro rojo numerado alrededor de cada elemento con diferencias
    reales, preservando los colores originales de la captura (sin overlay sólido).
    El número de cada recuadro se agrega a cada diferencia in-place para poder
    correlacionarlo con la lista clickeable del informe.
    """
    marcada = candidata.copy()
    trazo = ImageDraw.Draw(marcada)
    numero = 0
    for d in diferencias:
        if not d["rect"]:
            continue
        numero += 1
        d["numero"] = numero
        rect = d["rect"]
        margen = 4
        caja = (
            max(0, rect["x"] - margen), max(0, rect["y"] - margen),
            min(marcada.width, rect["x"] + rect["w"] + margen),
            min(marcada.height, rect["y"] + rect["h"] + margen),
        )
        for grosor in range(3):
            trazo.rectangle(
                (caja[0] - grosor, caja[1] - grosor, caja[2] + grosor, caja[3] + grosor),
                outline=(220, 30, 30),
            )
        texto = str(numero)
        ancho_etq, alto_etq = 20, 18
        ly = caja[1] - alto_etq if caja[1] - alto_etq > 0 else caja[1]
        trazo.rectangle((caja[0], ly, caja[0] + ancho_etq, ly + alto_etq), fill=(220, 30, 30))
        trazo.text((caja[0] + 6, ly + 3), texto, fill=(255, 255, 255))
    return marcada


def comparar_pagina(pagina, captura_base, captura_candidata):
    candidata_img, mascara, porcentaje = comparar_pixeles(
        captura_base["screenshot"], captura_candidata["screenshot"]
    )
    diferencias = comparar_elementos(
        pagina, mascara, captura_base["estilos"], captura_candidata["estilos"]
    )
    marcada = marcar_diferencias(candidata_img, diferencias)

    os.makedirs(os.path.join(config.DIR_CAPTURAS, "diff"), exist_ok=True)
    ruta_diff = os.path.join(config.DIR_CAPTURAS, "diff", f"{pagina}.png")
    marcada.save(ruta_diff)

    return ResultadoComparacion(
        pagina=pagina,
        porcentaje_diferencia=porcentaje,
        imagen_diff=ruta_diff,
        supera_umbral=porcentaje > config.UMBRAL_PORCENTAJE,
        diferencias_css=diferencias,
    )
