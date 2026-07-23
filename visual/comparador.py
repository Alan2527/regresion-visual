"""Comparación entre versiones basada exclusivamente en geometría: para cada
elemento real de la página (div, botón, imagen, link, etc. dentro del
contenedor inspeccionado) se compara su ancho, alto y posición renderizados
(getBoundingClientRect) entre la versión base y la candidata. No hay diff de
píxeles — solo el elemento cuyo tamaño o posición realmente cambió se marca
con un recuadro rojo numerado sobre la captura.
"""
import os
from dataclasses import dataclass, field

from PIL import Image, ImageDraw

from visual import config


@dataclass
class ResultadoComparacion:
    pagina: str
    imagen_diff: str
    diferencias: list = field(default_factory=list)

    @property
    def tiene_diferencias(self):
        return len(self.diferencias) > 0


CAMPOS_GEOMETRIA = (("w", "ancho"), ("h", "alto"), ("x", "posición X"), ("y", "posición Y"))


def _rect_valido(rect):
    return bool(rect) and (rect.get("w", 0) > 0 or rect.get("h", 0) > 0)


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


def comparar_elementos(elementos_base, elementos_candidata):
    """Compara TODOS los elementos escaneados entre versiones por ancho, alto
    y posición renderizados. Un elemento se marca como diferente si el delta
    en cualquiera de esos cuatro campos supera config.UMBRAL_GEOMETRIA_PX,
    o si directamente ya no está presente en la versión candidata.
    """
    diferencias = []

    for ruta, en_base in elementos_base.items():
        en_candidata = elementos_candidata.get(ruta)
        etiqueta = _etiqueta_legible(en_base)

        if not en_candidata:
            diferencias.append({
                "tipo": "ausente", "elemento": etiqueta, "ruta": ruta,
                "descripcion": "El elemento ya no está presente en la versión candidata",
                "rect": None, "cambios": [],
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

        if cambios:
            diferencias.append({
                "tipo": "geometria", "elemento": etiqueta, "ruta": ruta,
                "rect": rect_candidata if _rect_valido(rect_candidata) else None,
                "cambios": cambios,
            })

    return diferencias


def marcar_diferencias(candidata, diferencias):
    """Dibuja un recuadro rojo numerado alrededor de cada elemento cuyo ancho,
    alto o posición cambió, preservando los colores originales de la captura
    (sin overlay sólido). El número se agrega a cada diferencia in-place para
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
    candidata_img = Image.open(captura_candidata["screenshot"]).convert("RGB")
    diferencias = comparar_elementos(captura_base["elementos"], captura_candidata["elementos"])
    marcada = marcar_diferencias(candidata_img, diferencias)

    os.makedirs(os.path.join(config.DIR_CAPTURAS, "diff"), exist_ok=True)
    ruta_diff = os.path.join(config.DIR_CAPTURAS, "diff", f"{pagina}.png")
    marcada.save(ruta_diff)

    return ResultadoComparacion(
        pagina=pagina,
        imagen_diff=ruta_diff,
        diferencias=diferencias,
    )
