"""Informe HTML con las capturas lado a lado y el resultado de cada comparación."""
import os
import shutil

from visual import config

PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Informe de regresión visual</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #f4f6f8; margin: 0; padding: 30px; }}
  h1 {{ color: #17304a; }}
  .resumen {{ color: #555; margin-bottom: 24px; }}
  .pagina {{ background: #fff; border-radius: 10px; padding: 22px; margin-bottom: 26px;
             box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
  .pagina h2 {{ margin-top: 0; color: #17304a; }}
  .estado {{ display: inline-block; padding: 3px 14px; border-radius: 999px; font-weight: 600;
             font-size: 0.85rem; margin-left: 10px; }}
  .ok {{ background: #d8f5dd; color: #1c7a2e; }}
  .falla {{ background: #fde3e3; color: #b91c1c; }}
  .fila {{ display: flex; gap: 14px; margin-top: 16px; }}
  .col {{ flex: 1; min-width: 0; }}
  .col h3 {{ font-size: 0.9rem; color: #555; margin: 0 0 8px; }}
  img {{ width: 100%; border: 1px solid #ddd; border-radius: 6px; }}
</style>
</head>
<body>
<h1>Informe de regresión visual</h1>
<p class="resumen">Comparación pixel a pixel entre la versión base y la candidata.
Umbral de tolerancia: {umbral}% de píxeles.</p>
{secciones}
</body>
</html>"""

SECCION = """<div class="pagina">
<h2>{pagina}<span class="estado {clase}">{estado} · {pct}% de diferencia</span></h2>
<div class="fila">
  <div class="col"><h3>Versión base</h3><img src="{base}"></div>
  <div class="col"><h3>Versión candidata</h3><img src="{candidata}"></div>
  <div class="col"><h3>Diferencias marcadas</h3><img src="{diff}"></div>
</div>
</div>"""


def generar(resultados, rutas_base, rutas_candidata):
    os.makedirs(config.DIR_INFORME, exist_ok=True)
    dir_imagenes = os.path.join(config.DIR_INFORME, "imagenes")
    os.makedirs(dir_imagenes, exist_ok=True)

    secciones = []
    for resultado in resultados:
        nombres = {}
        for etiqueta, origen in (
            ("base", rutas_base[resultado.pagina]),
            ("candidata", rutas_candidata[resultado.pagina]),
            ("diff", resultado.imagen_diff),
        ):
            destino = f"imagenes/{resultado.pagina}_{etiqueta}.png"
            shutil.copy(origen, os.path.join(config.DIR_INFORME, destino))
            nombres[etiqueta] = destino

        secciones.append(SECCION.format(
            pagina=resultado.pagina.capitalize(),
            clase="falla" if resultado.supera_umbral else "ok",
            estado="DIFERENCIAS DETECTADAS" if resultado.supera_umbral else "SIN CAMBIOS",
            pct=resultado.porcentaje_diferencia,
            **nombres,
        ))

    salida = os.path.join(config.DIR_INFORME, "index.html")
    with open(salida, "w", encoding="utf-8") as archivo:
        archivo.write(PLANTILLA.format(
            umbral=config.UMBRAL_PORCENTAJE,
            secciones="\n".join(secciones),
        ))
    return salida
