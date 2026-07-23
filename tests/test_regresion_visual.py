"""Regresión visual como suite de Pytest.

Compara la versión base (standard_user) contra la candidata (problem_user),
tanto a nivel de píxeles como de propiedades CSS estructurales por elemento.
SauceDemo planta defectos visuales en problem_user, por lo que la detección
de diferencias en inventario es el comportamiento esperado de la herramienta:
se documenta como xfail estricto.
"""
import allure
import pytest

from visual import config
from visual.capturador import capturar_ambas_versiones
from visual.comparador import comparar_pagina
from visual.informe import generar


@pytest.fixture(scope="module")
def capturas():
    base, candidata = capturar_ambas_versiones()
    return base, candidata


@pytest.fixture(scope="module")
def resultados_acumulados(capturas):
    resultados = []
    yield resultados
    base, candidata = capturas
    if resultados:
        generar(resultados, base, candidata)


@allure.feature("Regresión visual")
@pytest.mark.visual
class TestRegresionVisual:

    def _comparar(self, capturas, resultados_acumulados, pagina):
        base, candidata = capturas
        resultado = comparar_pagina(pagina, base[pagina], candidata[pagina])
        resultados_acumulados.append(resultado)
        with open(resultado.imagen_diff, "rb") as archivo:
            allure.attach(archivo.read(), name=f"diff_{pagina}",
                          attachment_type=allure.attachment_type.PNG)
        if resultado.diferencias_css:
            def _resumen_de(d):
                if d.get("descripcion"):
                    return d["descripcion"]
                if d.get("cambios_css"):
                    return "; ".join(
                        f"{c['propiedad']} ({c['base']} → {c['candidata']})" for c in d["cambios_css"]
                    )
                return "diferencia visual (píxeles distintos en la zona del elemento)"

            resumen = "\n".join(
                f"- {d['elemento']}: {_resumen_de(d)}" for d in resultado.diferencias_css
            )
            allure.attach(resumen, name=f"diferencias_css_{pagina}",
                          attachment_type=allure.attachment_type.TEXT)
        return resultado

    @allure.title("BUG: el inventario de la versión candidata difiere de la base")
    @pytest.mark.xfail(reason="Defecto conocido: problem_user renderiza imágenes rotas en el catálogo", strict=True)
    def test_inventario(self, capturas, resultados_acumulados):
        resultado = self._comparar(capturas, resultados_acumulados, "inventario")
        assert not resultado.supera_umbral, (
            f"{resultado.porcentaje_diferencia}% de los píxeles difiere de la versión base"
        )

    @allure.title("El carrito vacío se ve idéntico en ambas versiones")
    def test_carrito(self, capturas, resultados_acumulados):
        resultado = self._comparar(capturas, resultados_acumulados, "carrito")
        assert not resultado.supera_umbral, (
            f"{resultado.porcentaje_diferencia}% de los píxeles difiere de la versión base"
        )
