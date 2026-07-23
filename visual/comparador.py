"""Comparación entre versiones: para cada elemento real de la página (div,
botón, imagen, link, etc. dentro del contenedor inspeccionado) se compara su
ancho, alto y posición renderizados (getBoundingClientRect), más un set de
propiedades CSS computadas. Solo los elementos que realmente cambiaron se
marcan con un recuadro rojo numerado sobre la captura — esto es lo que
importa en una regresión visual: qué componente se movió, se achicó/agrandó,
o desapareció, no un recuadro genérico sobre "algo cambió en la pantalla".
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


CAMPOS_GEOMETRIA = (("w", "ancho"), ("h", "alto"), ("x", "posición X"), ("y", "posición Y"))
PROPIEDADES_GEOMETRIA = {nombre for _, nombre in CAMPOS_GEOMETRIA}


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


def _etiqueta_legible(info):
    partes = [info["tag"]]
    if info.get("id"):
        partes.append(f'#{info["id"]}')
    elif info.get("clase"):
        primera_clase = info["clase"].split()[0]
        partes.append(f'.{primera_clase}')
    etiqueta = "".join(partes)
    if info.get("texto"):
        etiqueta += f' "{info["texto"]}"'
    return etiqueta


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


def comparar_elementos(mascara, elementos_base, elementos_candidata):
    """Compara TODOS los elementos escaneados entre versiones: ancho, alto y
    posición renderizados (siempre) más propiedades CSS computadas. Un
    elemento se marca como diferente si su tamaño/posición cambió más que
    config.UMBRAL_GEOMETRIA_PX, si alguna propiedad CSS cambió, o si no
    hubo cambio "medible" pero sí hay píxeles distintos dentro de su región.
    """
    diferencias = []

    for ruta, en_base in elementos_base.items():
        en_candidata = elementos_candidata.get(ruta)
        etiqueta = _etiqueta_legible(en_base)

        if not en_candidata:
            diferencias.append({
                "tipo": "ausente", "elemento": etiqueta, "ruta": ruta,
                "descripcion": "El elemento ya no está presente en la versión candidata",
                "rect": None, "cambios_css": [],
            })
            continue

        rect_base, rect_candidata = en_base["rect"], en_candidata["rect"]
        cambios = []

        for campo, nombre in CAMPOS_GEOMETRIA:
            delta = abs(rect_base[campo] - rect_candidata[campo])
            if delta > config.UMBRAL_GEOMETRIA_PX:
                cambios.append({
                    "propiedad": nombre,
                    "base": f'{rect_base[campo]}px',
                    "candidata": f'{rect_candidata[campo]}px',
                })

        for prop in config.PROPIEDADES_CSS:
            valor_base = en_base["props"].get(prop)
            valor_candidata = en_candidata["props"].get(prop)
            if valor_base != valor_candidata:
                cambios.append({"propiedad": prop, "base": valor_base, "candidata": valor_candidata})

        cambio_visual = False
        if not cambios:
            caja = _caja_desde_rect(rect_candidata, mascara.width, mascara.height)
            if caja:
                cambio_visual = mascara.crop(caja).getbbox() is not None

        if not cambios and not cambio_visual:
            continue

        if any(c["propiedad"] in PROPIEDADES_GEOMETRIA for c in cambios):
            tipo = "geometria"
        elif cambios:
            tipo = "cambio_css"
        else:
            tipo = "visual"

        diferencias.append({
            "tipo": tipo, "elemento": etiqueta, "ruta": ruta,
            "rect": rect_candidata if _rect_valido(rect_candidata) else None,
            "cambios_css": cambios,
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
        mascara, captura_base["elementos"], captura_candidata["elementos"]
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
