"""Punto de entrada: python -m visual

Captura ambas versiones, compara imagen y CSS estructural página por página,
y genera el informe HTML. Termina con código 1 si alguna página supera el
umbral de píxeles (pensado para CI).
"""
import sys

from visual import config
from visual.capturador import capturar_ambas_versiones
from visual.comparador import comparar_pagina
from visual.informe import generar


def main():
    print("Capturando versión base y candidata...")
    base, candidata = capturar_ambas_versiones()

    resultados = []
    for pagina in config.PAGINAS:
        resultado = comparar_pagina(pagina, base[pagina], candidata[pagina])
        estado = "DIFERENCIAS" if resultado.supera_umbral else "ok"
        print(f"  {pagina}: {resultado.porcentaje_diferencia}% de píxeles [{estado}], "
              f"{len(resultado.diferencias_css)} diferencias de CSS")
        resultados.append(resultado)

    informe = generar(resultados, base, candidata)
    print(f"Informe generado en: {informe}")

    if any(r.supera_umbral for r in resultados):
        print("Se detectaron diferencias visuales por encima del umbral.")
        sys.exit(1)


if __name__ == "__main__":
    main()
