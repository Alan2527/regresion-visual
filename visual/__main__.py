"""Punto de entrada: python -m visual

Captura ambas versiones y compara la geometría (ancho, alto, posición) de
cada elemento página por página, y genera el informe HTML. Termina con
código 1 si alguna página tiene elementos con diferencias (pensado para CI).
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
        estado = "DIFERENCIAS" if resultado.tiene_diferencias else "ok"
        print(f"  {pagina}: [{estado}], {len(resultado.diferencias)} elementos con diferencias de tamaño/posición")
        resultados.append(resultado)

    informe = generar(resultados, base, candidata)
    print(f"Informe generado en: {informe}")

    if any(r.tiene_diferencias for r in resultados):
        print("Se detectaron elementos con diferencias de ancho, alto o posición.")
        sys.exit(1)


if __name__ == "__main__":
    main()
