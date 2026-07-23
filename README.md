# Regresión Visual Automatizada — Selenium + Pillow

![CI](https://github.com/Alan2527/regresion-visual/actions/workflows/regresion-visual.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.x-green)
![Pillow](https://img.shields.io/badge/Pillow-10.x-purple)

Herramienta de **regresión visual** construida desde cero: captura dos versiones del mismo sitio, las compara **pixel a pixel** y también a nivel de **propiedades CSS computadas por elemento** (font-size, color, márgenes, dimensiones...), y genera un informe interactivo donde cada diferencia estructural se puede clickear para resaltarla sobre la captura.

📊 **[Ver el último informe en vivo →](https://alan2527.github.io/regresion-visual/)**

> Réplica pública, en una versión más simple y sin backend, del motor de VRT (Visual Regression Testing) que construí en **[QAVision](https://github.com/Alan2527/QAVision)** — una suite propia de auditoría de calidad con FastAPI + Playwright + Supabase. Acá el foco está en el motor de comparación en sí: mismo enfoque de diff estructural + resaltado interactivo, aplicado con Selenium y Pillow sobre un sitio público.

## Cómo simula dos versiones

[SauceDemo](https://www.saucedemo.com) renderiza el mismo sitio con defectos plantados para el usuario `problem_user`. Eso permite tratar a `standard_user` como **versión base** y a `problem_user` como **versión candidata** — el equivalente a comparar producción contra un release candidate antes de cada deploy.

## Qué demuestra este proyecto

- **Diff de píxeles con doble umbral**: sensibilidad por pixel (evita falsos positivos por anti-aliasing) y tolerancia porcentual por página.
- **Diff estructural de CSS**: para un set de elementos clave por página, extrae propiedades computadas (`getComputedStyle`) y su posición (`getBoundingClientRect`) en ambas versiones, y reporta qué cambió — no solo *que* algo cambió, sino *qué propiedad* y *con qué valores*.
- **Resaltado interactivo**: cada diferencia de CSS es clickeable en el informe y dibuja un recuadro sobre la zona exacta de la imagen, usando la posición capturada del elemento.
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
│   ├── capturador.py     # Login, captura de pantalla y extracción de estilos CSS por elemento
│   ├── comparador.py     # Diff de píxeles + diff estructural de CSS
│   ├── informe.py        # Informe HTML interactivo (resaltado por click)
│   ├── config.py         # Usuarios, páginas, elementos a inspeccionar, umbrales
│   └── __main__.py       # Modo CLI para pipelines
├── tests/                # La misma comparación como suite de Pytest
└── .github/workflows/    # CI: ejecuta y publica el informe en GitHub Pages
```

---
*Proyecto de portfolio — [Alan Herrera](https://www.linkedin.com/in/alan-herrera-15b8a2215), Sr. QA Analyst.*
