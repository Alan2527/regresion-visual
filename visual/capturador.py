"""Captura de pantallas y de estilos computados de ambas 'versiones' del sitio."""
import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from visual import config


def _driver():
    opciones = Options()
    if config.HEADLESS:
        opciones.add_argument("--headless=new")
    opciones.add_argument(f"--window-size={config.VENTANA[0]},{config.VENTANA[1]}")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--hide-scrollbars")
    opciones.add_argument("--force-device-scale-factor=1")
    return webdriver.Chrome(options=opciones)


def _login(driver, usuario):
    driver.get(config.BASE_URL)
    espera = WebDriverWait(driver, 10)
    espera.until(EC.visibility_of_element_located((By.ID, "user-name"))).send_keys(usuario)
    driver.find_element(By.ID, "password").send_keys(config.PASSWORD)
    driver.find_element(By.ID, "login-button").click()
    espera.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".title")))


def _altura_total(driver):
    return driver.execute_script(
        "return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)"
    )


_JS_EXTRAER_ESTILO = """
const el = document.querySelector(arguments[0]);
if (!el) return null;
const cs = getComputedStyle(el);
const rect = el.getBoundingClientRect();
const props = {};
arguments[1].forEach(p => props[p] = cs.getPropertyValue(p));
return {props: props, rect: {x: rect.x, y: rect.y, w: rect.width, h: rect.height}};
"""


def extraer_estilos(driver, selectores):
    """Extrae propiedades CSS computadas y posición en pantalla de cada selector.

    Devuelve {selector: {"props": {...}, "rect": {...}}}, omitiendo selectores
    cuyo elemento no existe en el DOM.
    """
    resultado = {}
    for selector in selectores:
        datos = driver.execute_script(_JS_EXTRAER_ESTILO, selector, config.PROPIEDADES_CSS)
        if datos is not None:
            resultado[selector] = datos
    return resultado


def capturar_version(usuario, etiqueta):
    """Captura pantallas y estilos de todas las páginas configuradas para un usuario."""
    destino = os.path.join(config.DIR_CAPTURAS, etiqueta)
    os.makedirs(destino, exist_ok=True)
    capturas = {}
    driver = _driver()
    try:
        _login(driver, usuario)
        for nombre, ruta_pagina in config.PAGINAS.items():
            driver.get(config.BASE_URL + ruta_pagina)
            WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, ".title"))
            )
            driver.set_window_size(config.VENTANA[0], max(_altura_total(driver), config.VENTANA[1]))

            selectores = list(config.ELEMENTOS_A_INSPECCIONAR.get(nombre, {}).keys())
            estilos = extraer_estilos(driver, selectores)

            archivo = os.path.join(destino, f"{nombre}.png")
            driver.save_screenshot(archivo)
            capturas[nombre] = {"screenshot": archivo, "estilos": estilos}
    finally:
        driver.quit()
    return capturas


def capturar_ambas_versiones():
    base = capturar_version(config.USUARIO_BASE, "base")
    candidata = capturar_version(config.USUARIO_CANDIDATA, "candidata")
    return base, candidata
