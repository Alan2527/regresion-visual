# Regresión Visual Automatizada — Selenium + Pillow

![CI](https://github.com/Alan2527/regresion-visual/actions/workflows/regresion-visual.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.x-green)
![Pillow](https://img.shields.io/badge/Pillow-10.x-purple)

Herramienta de **regresión visual** construida desde cero: captura dos versiones del mismo sitio y compara, elemento por elemento, **tamaño, posición, tipografía, color, visibilidad, apilamiento (z-index), interactividad (cursor/pointer-events), recorte de contenido (overflow) y texto**, y genera un informe interactivo donde cada diferencia se puede clickear para resaltarla sobre la captura.

📊 **[Ver el último informe en vivo →](https://alan2527.github.io/regresion-visual/)**

> Réplica pública, en una versión más simple y sin backend, del motor de VRT (Visual Regression Testing) que construí en **[QAVision](https://github.com/Alan2527/QAVision)** — una suite propia de auditoría de calidad con FastAPI + Playwright + Supabase. Acá el foco está en el motor de comparación en sí: mismo enfoque de diff estructural + resaltado interactivo, aplicado con Selenium y Pillow sobre un sitio público.

## Cómo simula dos versiones

[SauceDemo](https://www.saucedemo.com) renderiza el mismo sitio con defectos plantados para el usuario `problem_user`. Eso permite tratar a `standard_user` como **versión base** y a `problem_user` como **versión candidata** — el equivalente a comparar producción contra un release candidate antes de cada deploy.

## Qué demuestra este proyecto

- **Diff estructural por elemento, no por píxel**: recorre automáticamente todos los divs, botones, imágenes, links, etc. de cada página y compara, uno por uno, ancho/alto/posición (`getBoundingClientRect`) y un set de propiedades CSS computadas — no un diff de imagen genérico, sino *qué componente concreto* y *qué le pasó*.
- **9 categorías de diferencia**, cada una con su propio color en el informe: tamaño, posición, tipografía, color, visibilidad, apilamiento (z-index/position — un elemento tapado por otro), interactividad (cursor/pointer-events — un botón que dejó de responder), recorte (overflow/white-space — texto cortado por un contenedor) y contenido (texto que cambió). También detecta elementos ausentes o nuevos entre versiones.
- **Resaltado interactivo**: cada diferencia detectada es clickeable en el informe y dibuja un recuadro sobre la zona exacta de la imagen, usando la posición capturada del elemento.
- **Informe publicado automáticamente**: cada push corre la comparación y publica el resultado en GitHub Pages, sin pasos manuales.
- **Doble modo de uso**: como suite de Pytest (con adjuntos en Allure) o como herramienta CLI para pipelines (`python -m visual`, exit code 1 si hay diferencias).

## Uso

```bash
pip install -r requirements.txt

# Como herramienta CLI (pensada para CI)
python -m visual

# Como suite de Pytest
pytest -m visual
```

## Estructura

```
├── visual/
│   ├── capturador.py     # Login, captura de pantalla y extracción de geometría por elemento
│   ├── comparador.py     # Diff estructural de ancho, alto y posición por elemento
│   ├── informe.py        # Informe HTML interactivo (resaltado por click)
│   ├── config.py         # Usuarios, páginas, elementos a inspeccionar, umbrales
│   └── __main__.py       # Modo CLI para pipelines
├── tests/                # La misma comparación como suite de Pytest
└── .github/workflows/    # CI: ejecuta y publica el informe en GitHub Pages
```

---
*Proyecto de portfolio — [Alan Herrera](https://www.linkedin.com/in/alan-herrera-15b8a2215), Sr. QA Analyst.*
