"""Configuración de la comparación visual."""
import os

BASE_URL = "https://www.saucedemo.com/"
PASSWORD = "secret_sauce"

# La "versión base" (estable) y la "versión candidata" (a validar) del mismo sitio.
# SauceDemo renderiza el sitio con defectos visuales para problem_user, lo que
# permite simular la comparación entre una versión promovida y una candidata.
USUARIO_BASE = "standard_user"
USUARIO_CANDIDATA = "problem_user"

# Páginas a comparar: nombre → ruta posterior al login
PAGINAS = {
    "inventario": "inventory.html",
    "carrito": "cart.html",
}

VENTANA = (1400, 1000)
UMBRAL_PIXEL = 25        # diferencia RGB mínima para considerar un pixel cambiado
UMBRAL_PORCENTAJE = 0.1  # % de píxeles cambiados tolerado antes de marcar la página

DIR_CAPTURAS = os.getenv("DIR_CAPTURAS", "capturas")
DIR_INFORME = os.getenv("DIR_INFORME", "informe")
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
