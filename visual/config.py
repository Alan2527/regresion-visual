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
# realmente cambió. En 0: cualquier diferencia de tamaño o posición se marca.
UMBRAL_GEOMETRIA_PX = 0

# Propiedades CSS computadas que se comparan por elemento, agrupadas por
# categoría (la categoría es la que se muestra como etiqueta en el informe).
PROPIEDADES_CSS = {
    "tipografia": ["font-family", "font-size", "font-weight", "text-align", "text-decoration-line"],
    "color": ["color", "background-color", "border-color"],
    "visibilidad": ["opacity", "visibility", "display"],
    # Orden de apilamiento: un z-index/position distinto puede hacer que un
    # elemento quede tapado por otro aunque nada más haya cambiado.
    "apilamiento": ["z-index", "position"],
    # Interactividad: un botón/link que dejó de ser clickeable (cursor
    # default en vez de pointer, o pointer-events desactivado) sin que se
    # note a simple vista.
    "interactividad": ["cursor", "pointer-events"],
    # Recorte de contenido: un contenedor que se achica puede cortar texto o
    # imágenes por overflow sin que el elemento cambie de tamaño él mismo.
    "recorte": ["overflow", "overflow-x", "overflow-y", "text-overflow", "white-space"],
}

VENTANA = (1400, 1000)

DIR_CAPTURAS = os.getenv("DIR_CAPTURAS", "capturas")
DIR_INFORME = os.getenv("DIR_INFORME", "informe")
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
