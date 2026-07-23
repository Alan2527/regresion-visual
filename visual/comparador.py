"""Comparación entre versiones, elemento por elemento (div, botón, imagen,
link, etc. dentro del contenedor inspeccionado). Cada diferencia se clasifica
en una categoría concreta para que el informe distinga qué tipo de problema
es, en vez de un genérico "algo cambió":

- tamaño       → ancho/alto renderizados distintos
- posición     → X/Y renderizados distintos
- tipografia   → font-family, font-size, font-weight, text-align, subrayado
- color        → color de texto, fondo o borde
- visibilidad  → opacity, visibility, display (elemento oculto/mostrado)
- apilamiento  → z-index/position distinto (puede quedar tapado por otro elemento)
- interactividad → cursor/pointer-events (dejó de "parecer" o de ser clickeable)
- recorte      → overflow/white-space (contenido cortado por el contenedor)
- contenido    → cambió el texto directo del elemento
- ausente      → el elemento estaba en la base y ya no está en la candidata
- nuevo        → el elemento aparece en la candidata pero no estaba en la base

No hay diff de píxeles: todo se basa en comparar los datos reales del DOM.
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


CAMPOS_TAMANO = (("w", "ancho"), ("h", "alto"))
CAMPOS_POSICION = (("x", "posición X"), ("y", "posición Y"))

COLOR_RECUADRO = {
    "tamano": (220, 30, 30),
    "posicion": (234, 140, 20),
    "tipografia": (139, 92, 246),
    "color": (236, 72, 153),
    "visibilidad": (56, 189, 248),
    "apilamiento": (168, 85, 247),
    "interactividad": (250, 204, 21),
    "recorte": (45, 212, 191),
    "contenido": (96, 165, 250),
}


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


def _cambios_de_elemento(en_base, en_candidata):
    """Compara un mismo elemento entre versiones y devuelve la lista de
    cambios encontrados, cada uno con su categoría."""
    cambios = []
    rect_base, rect_candidata = en_base["rect"], en_candidata["rect"]

    for campo, nombre in CAMPOS_TAMANO:
        delta = abs(rect_base[campo] - rect_candidata[campo])
        if delta > config.UMBRAL_GEOMETRIA_PX:
            cambios.append({"categoria": "tamano", "propiedad": nombre,
                             "base": f'{rect_base[campo]}px', "candidata": f'{rect_candidata[campo]}px'})

    for campo, nombre in CAMPOS_POSICION:
        delta = abs(rect_base[campo] - rect_candidata[campo])
        if delta > config.UMBRAL_GEOMETRIA_PX:
            cambios.append({"categoria": "posicion", "propiedad": nombre,
                             "base": f'{rect_base[campo]}px', "candidata": f'{rect_candidata[campo]}px'})

    for categoria, propiedades in config.PROPIEDADES_CSS.items():
        for prop in propiedades:
            valor_base = en_base["props"].get(prop)
            valor_candidata = en_candidata["props"].get(prop)
            if valor_base != valor_candidata:
                cambios.append({"categoria": categoria, "propiedad": prop,
                                 "base": valor_base, "candidata": valor_candidata})

    texto_base = (en_base.get("texto") or "").strip()
    texto_candidata = (en_candidata.get("texto") or "").strip()
    if texto_base != texto_candidata:
        cambios.append({"categoria": "contenido", "propiedad": "texto",
                         "base": texto_base or "(vacío)", "candidata": texto_candidata or "(vacío)"})

    return cambios


def comparar_elementos(elementos_base, elementos_candidata):
    """Compara TODOS los elementos escaneados entre versiones: tamaño,
    posición, tipografía, color, visibilidad y contenido de texto. También
    detecta elementos que desaparecieron o que son nuevos en la candidata.
    """
    diferencias = []

    for ruta, en_base in elementos_base.items():
        en_candidata = elementos_candidata.get(ruta)
        etiqueta = _etiqueta_legible(en_base)

        if not en_candidata:
            diferencias.append({
                "tipo": "ausente", "elemento": etiqueta, "ruta": ruta,
                "descripcion": "El elemento ya no está presente en la versión candidata",
                "rect": None, "cambios": [], "categorias": ["ausente"],
            })
            continue

        cambios = _cambios_de_elemento(en_base, en_candidata)
        if not cambios:
            continue

        rect_candidata = en_candidata["rect"]
        categorias = sorted({c["categoria"] for c in cambios})
        diferencias.append({
            "tipo": "cambio", "elemento": etiqueta, "ruta": ruta,
            "rect": rect_candidata if _rect_valido(rect_candidata) else None,
            "cambios": cambios, "categorias": categorias,
        })

    for ruta, en_candidata in elementos_candidata.items():
        if ruta not in elementos_base:
            etiqueta = _etiqueta_legible(en_candidata)
            rect_candidata = en_candidata["rect"]
            diferencias.append({
                "tipo": "nuevo", "elemento": etiqueta, "ruta": ruta,
                "descripcion": "El elemento no estaba en la versión base y aparece en la candidata",
                "rect": rect_candidata if _rect_valido(rect_candidata) else None,
                "cambios": [], "categorias": ["nuevo"],
            })

    return diferencias


def _color_para(diferencia):
    for categoria in diferencia["categorias"]:
        if categoria in COLOR_RECUADRO:
            return COLOR_RECUADRO[categoria]
    return (220, 30, 30)


def marcar_diferencias(candidata, diferencias):
    """Dibuja un recuadro numerado alrededor de cada elemento con diferencias
    reales (color según la categoría principal), preservando los colores
    originales de la captura. El número se agrega a cada diferencia in-place
    para correlacionarlo con la lista clickeable del informe.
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
        color = _color_para(d)
        margen = 4
        caja = (
            max(0, rect["x"] - margen), max(0, rect["y"] - margen),
            min(marcada.width, rect["x"] + rect["w"] + margen),
            min(marcada.height, rect["y"] + rect["h"] + margen),
        )
        for grosor in range(3):
            trazo.rectangle(
                (caja[0] - grosor, caja[1] - grosor, caja[2] + grosor, caja[3] + grosor),
                outline=color,
            )
        texto = str(numero)
        ancho_etq, alto_etq = 20, 18
        ly = caja[1] - alto_etq if caja[1] - alto_etq > 0 else caja[1]
        trazo.rectangle((caja[0], ly, caja[0] + ancho_etq, ly + alto_etq), fill=color)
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
