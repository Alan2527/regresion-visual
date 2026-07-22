# Regresión Visual Automatizada — Selenium + Pillow

![CI](https://github.com/Alan2527/regresion-visual/actions/workflows/regresion-visual.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.x-green)
![Pillow](https://img.shields.io/badge/Pillow-10.x-purple)

Herramienta de **regresión visual** construida desde cero: captura dos versiones del mismo sitio, las compara pixel a pixel y genera un informe HTML con las **diferencias marcadas en rojo**, lado a lado.

> Réplica pública de una técnica que implementé profesionalmente para validar despliegues:
> comparar la versión **promovida** (estable) contra la **candidata** antes de cada release,
> detectando automáticamente regresiones visuales que escapan a la revisión manual.

## Cómo simula dos versiones

[SauceDemo](https://www.saucedemo.com) renderiza el mismo sitio con defectos visuales plantados para el usuario `problem_user`. Eso permite tratar a `standard_user` como **versión base** y a `problem_user` como **versión candidata** — el equivalente exacto de comparar producción contra un release candidate.

## Qué demuestra este proyecto

- **Captura de página completa** normalizada (viewport fijo, sin scrollbars, escala 1:1) para comparaciones estables.
- **Diff pixel a pixel con doble umbral**: sensibilidad por pixel (evita falsos positivos por anti-aliasing) y tolerancia porcentual por página.
- **Diferencias resaltadas**: máscara roja sobre las zonas cambiadas + bounding box, sobre la captura candidata.
- **Informe HTML autocontenido**: base | candidata | diff lado a lado, con porcentaje de cambio y veredicto por página.
- **Doble modo de uso**: como suite de Pytest (con adjuntos en Allure) o como herramienta CLI para pipelines (`python -m visual`, exit code 1 si hay diferencias).

## Uso

```bash
pip install -r requirements.txt

# Como herramienta CLI (pensada para CI)
python -m visual

# Como suite de Pytest
pytest -m visual
```

El informe queda en `informe/index.html`:

| Página | Resultado esperado |
|---|---|
| Inventario | 🔴 Diferencias detectadas (imágenes rotas de `problem_user`) |
| Carrito | 🟢 Sin cambios |

## Estructura

```
├── visual/
│   ├── capturador.py     # Login y captura normalizada de ambas versiones
│   ├── comparador.py     # Diff pixel a pixel + marcado de diferencias
│   ├── informe.py        # Informe HTML lado a lado
│   ├── config.py         # Usuarios, páginas, umbrales
│   └── __main__.py       # Modo CLI para pipelines
├── tests/                # La misma comparación como suite de Pytest
└── .github/workflows/    # CI: ejecuta y publica el informe como artefacto
```

---
*Proyecto de portfolio — [Alan Herrera](https://www.linkedin.com/in/alan-herrera-15b8a2215), Sr. QA Analyst.*
