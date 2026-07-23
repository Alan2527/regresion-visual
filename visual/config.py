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

# Contenedor raíz dentro del cual se escanean automáticamente los elementos de
# cada página (en vez de una lista fija a mano): todo lo que esté ahí adentro
# se inspecciona.
CONTENEDORES = {
    "inventario": "#inventory_container",
    "carrito": ".cart_list",
}

# Etiquetas HTML que se recorren dentro del contenedor. Cualquier div, botón,
# imagen, link, input, etc. que cambie de tamaño o posición entre versiones
# queda marcado — no solo un puñado de elementos elegidos a mano.
TAGS_A_INSPECCIONAR = [
    "div", "button", "img", "a", "input", "span", "h1", "h2", "h3", "p", "li",
]

# Tolerancia en píxeles antes de considerar que un ancho/alto/posición
# realmente cambió (evita falsos positivos por redondeo de subpíxel).
UMBRAL_GEOMETRIA_PX = 3

# Propiedades CSS computadas adicionales que también se comparan por elemento
# (más allá de ancho/alto/posición, que se comparan siempre de forma directa).
PROPIEDADES_CSS = [
    "font-size", "font-weight", "color", "background-color", "display", "opacity",
]

VENTANA = (1400, 1000)
UMBRAL_PIXEL = 25        # diferencia RGB mínima para considerar un pixel cambiado
UMBRAL_PORCENTAJE = 0.1  # % de píxeles cambiados tolerado antes de marcar la página

DIR_CAPTURAS = os.getenv("DIR_CAPTURAS", "capturas")
DIR_INFORME = os.getenv("DIR_INFORME", "informe")
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
