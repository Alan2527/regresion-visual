"""Captura de pantallas y, por cada elemento, de su geometría renderizada
(ancho, alto, posición), su texto y un set de propiedades CSS computadas
(tipografía, color, visibilidad), para ambas 'versiones' del sitio."""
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


_JS_EXTRAER_ELEMENTOS = """
function ruta(el, raiz) {
  const partes = [];
  let actual = el;
  while (actual && actual !== raiz) {
    const padre = actual.parentElement;
    if (!padre) break;
    const hermanos = Array.from(padre.children).filter(h => h.tagName === actual.tagName);
    const idx = hermanos.indexOf(actual) + 1;
    partes.unshift(actual.tagName.toLowerCase() + ':nth-of-type(' + idx + ')');
    actual = padre;
  }
  return partes.join(' > ');
}
const raiz = document.querySelector(arguments[0]);
if (!raiz) return [];
const tags = arguments[1];
const propiedades = arguments[2];
const elementos = Array.from(raiz.querySelectorAll(tags.join(',')));
return elementos.map(el => {
  const rect = el.getBoundingClientRect();
  const cs = getComputedStyle(el);
  const props = {};
  propiedades.forEach(p => props[p] = cs.getPropertyValue(p));
  // Solo el texto directo del elemento (no el de sus hijos), para no duplicar
  // el mismo cambio de contenido en cada nivel del árbol.
  let textoDirecto = '';
  el.childNodes.forEach(n => { if (n.nodeType === 3) textoDirecto += n.textContent; });
  return {
    ruta: ruta(el, raiz),
    tag: el.tagName.toLowerCase(),
    id: el.id || '',
    clase: (typeof el.className === 'string') ? el.className : '',
    texto: textoDirecto.trim().slice(0, 60),
    rect: {x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height)},
    props: props,
  };
});
"""


def extraer_elementos(driver, contenedor_selector, tags, propiedades_css):
    """Recorre TODOS los elementos (divs, botones, imágenes, links, etc.) dentro
    del contenedor indicado y extrae su posición/tamaño renderizado real
    (getBoundingClientRect), su texto directo y un set de propiedades CSS
    computadas.

    Cada elemento se identifica por una "ruta" estable (cadena de nth-of-type
    relativa al contenedor), lo que permite emparejar el mismo elemento entre
    la versión base y la candidata sin depender de una lista de selectores
    elegida a mano.

    Devuelve {ruta: {"tag":..., "id":..., "clase":..., "texto":..., "rect": {...}, "props": {...}}}.
    """
    datos = driver.execute_script(_JS_EXTRAER_ELEMENTOS, contenedor_selector, tags, propiedades_css)
    return {d["ruta"]: d for d in (datos or [])}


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

            contenedor = config.CONTENEDORES.get(nombre, "body")
            propiedades_planas = [p for lista in config.PROPIEDADES_CSS.values() for p in lista]
            elementos = extraer_elementos(driver, contenedor, config.TAGS_A_INSPECCIONAR, propiedades_planas)

            archivo = os.path.join(destino, f"{nombre}.png")
            driver.save_screenshot(archivo)
            capturas[nombre] = {"screenshot": archivo, "elementos": elementos}
    finally:
        driver.quit()
    return capturas


def capturar_ambas_versiones():
    base = capturar_version(config.USUARIO_BASE, "base")
    candidata = capturar_version(config.USUARIO_CANDIDATA, "candidata")
    return base, candidata
