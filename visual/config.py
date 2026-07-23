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

# Elementos clave a inspeccionar por página: selector CSS → etiqueta legible.
# Sobre cada uno se extraen propiedades CSS computadas y su posición en pantalla,
# para poder detectar diferencias estructurales (no solo de píxeles) y resaltarlas.
ELEMENTOS_A_INSPECCIONAR = {
    "inventario": {
        ".title": "Título de página",
        ".product_sort_container": "Selector de orden",
        ".inventory_item:nth-of-type(1) .inventory_item_name": "Nombre — producto 1",
        ".inventory_item:nth-of-type(1) .inventory_item_price": "Precio — producto 1",
        ".inventory_item:nth-of-type(1) button": "Botón agregar al carrito — producto 1",
        ".inventory_item:nth-of-type(1) .inventory_item_img img": "Imagen — producto 1",
        ".shopping_cart_link": "Ícono del carrito",
    },
    "carrito": {
        ".title": "Título de página",
        "#checkout": "Botón checkout",
        "#continue-shopping": "Botón seguir comprando",
    },
}

# Propiedades CSS computadas que se comparan entre versiones para cada elemento.
PROPIEDADES_CSS = [
    "font-size", "font-weight", "color", "background-color",
    "padding", "margin", "display", "opacity", "border-radius", "width", "height",
]

VENTANA = (1400, 1000)
UMBRAL_PIXEL = 25        # diferencia RGB mínima para considerar un pixel cambiado
UMBRAL_PORCENTAJE = 0.1  # % de píxeles cambiados tolerado antes de marcar la página

DIR_CAPTURAS = os.getenv("DIR_CAPTURAS", "capturas")
DIR_INFORME = os.getenv("DIR_INFORME", "informe")
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
