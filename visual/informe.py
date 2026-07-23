"""Informe HTML de regresión visual: cada elemento con diferencias reales
(tamaño, posición, tipografía, color, visibilidad o contenido) se marca con
un recuadro numerado sobre la captura, coloreado según la categoría; la
lista clickeable de diferencias se muestra a la derecha de la imagen. No hay
comparación de píxeles, todo se basa en datos reales del DOM.
"""
import json
import os
import shutil

from visual import config

PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Informe de Regresión Visual</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Mono:wght@400;500&family=Syne:wght@700;800&display=swap" rel="stylesheet">
<style>
:root {{ --green:#10b981; --surface:#0d0d0d; --border:#1a1a1a; --text:#e8e8e8; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ font-family:'DM Sans',sans-serif; background:#000; color:var(--text); }}
.font-title {{ font-family:'Syne',sans-serif; }}
.font-mono {{ font-family:'DM Mono',monospace; }}
.wrap {{ max-width:1400px; margin:0 auto; padding:48px 32px; }}
h1 {{ font-family:'Syne',sans-serif; font-size:2.4rem; font-weight:800; margin:0 0 6px; letter-spacing:-0.01em; }}
.meta {{ font-family:'DM Mono',monospace; font-size:12px; color:#666; display:flex; align-items:center; gap:8px; margin-bottom:34px; }}
.dot {{ width:8px; height:8px; border-radius:50%; background:var(--green); }}
.card {{ background:var(--surface); border:1px solid var(--border); border-radius:16px; overflow:hidden; margin-bottom:22px; }}
.card-head {{ padding:18px 22px; border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; }}
.card-head .tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; letter-spacing:.25em; text-transform:uppercase; font-weight:700; display:block; margin-bottom:3px; }}
.card-head h2 {{ font-family:'Syne',sans-serif; font-size:17px; font-weight:700; }}
.badge {{ font-family:'DM Mono',monospace; font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; padding:6px 14px; border-radius:8px; border:1px solid; }}
.badge.ok {{ color:var(--green); background:rgba(16,185,129,.1); border-color:rgba(16,185,129,.3); }}
.badge.falla {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.3); }}

.panel-diff {{ display:grid; grid-template-columns:1.4fr 1fr; gap:20px; padding:26px; align-items:start; }}
.panel-diff .tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; letter-spacing:.25em; text-transform:uppercase; font-weight:700; display:block; margin-bottom:12px; }}
.img-checker {{ background-image:linear-gradient(45deg,#0a0a0a 25%,transparent 25%),linear-gradient(-45deg,#0a0a0a 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#0a0a0a 75%),linear-gradient(-45deg,transparent 75%,#0a0a0a 75%);
  background-size:16px 16px; background-position:0 0,0 8px,8px -8px,-8px 0; border-radius:10px; overflow:auto; max-height:680px; position:relative; border:1px solid var(--border); }}
.img-wrap {{ position:relative; }}
.img-wrap img {{ width:100%; display:block; }}
.img-wrap canvas {{ position:absolute; inset:0; width:100%; height:100%; pointer-events:none; }}
.hint {{ font-family:'DM Mono',monospace; font-size:9px; color:#eab308; margin-top:10px; }}

.diff-panel {{ display:flex; flex-direction:column; min-width:0; }}
.diff-list {{ max-height:680px; overflow-y:auto; border:1px solid var(--border); border-radius:10px; }}
.css-empty {{ padding:26px; font-family:'DM Mono',monospace; font-size:11px; color:#444; text-align:center; }}
.diff-row {{ padding:12px 16px; border-bottom:1px solid #111; }}
.diff-row.clickeable {{ cursor:pointer; transition:.15s; }}
.diff-row.clickeable:hover {{ background:rgba(250,204,21,.05); }}
.diff-row.activo {{ background:rgba(250,204,21,.08); }}
.fila-head {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; flex-wrap:wrap; }}
.num-badge {{ font-family:'DM Mono',monospace; font-size:10px; font-weight:700; color:#fff; background:#dc1e1e; min-width:18px; height:18px; border-radius:5px; display:inline-flex; align-items:center; justify-content:center; }}
.el-tag {{ font-family:'DM Mono',monospace; font-size:11px; font-weight:700; color:#fff; }}
.tipo-tag {{ font-family:'DM Mono',monospace; font-size:8px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; padding:2px 6px; border-radius:4px; border:1px solid; }}
.tipo-tag.tamano {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.3); }}
.tipo-tag.posicion {{ color:#eab308; background:rgba(234,179,8,.1); border-color:rgba(234,179,8,.3); }}
.tipo-tag.tipografia {{ color:#a78bfa; background:rgba(167,139,250,.1); border-color:rgba(167,139,250,.3); }}
.tipo-tag.color {{ color:#f472b6; background:rgba(244,114,182,.1); border-color:rgba(244,114,182,.3); }}
.tipo-tag.visibilidad {{ color:#38bdf8; background:rgba(56,189,248,.1); border-color:rgba(56,189,248,.3); }}
.tipo-tag.apilamiento {{ color:#c084fc; background:rgba(168,85,247,.1); border-color:rgba(168,85,247,.3); }}
.tipo-tag.interactividad {{ color:#facc15; background:rgba(250,204,21,.1); border-color:rgba(250,204,21,.3); }}
.tipo-tag.recorte {{ color:#2dd4bf; background:rgba(45,212,191,.1); border-color:rgba(45,212,191,.3); }}
.tipo-tag.contenido {{ color:#60a5fa; background:rgba(96,165,250,.1); border-color:rgba(96,165,250,.3); }}
.tipo-tag.ausente {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.25); }}
.tipo-tag.nuevo {{ color:var(--green); background:rgba(16,185,129,.1); border-color:rgba(16,185,129,.3); }}
.prop-row {{ margin-top:6px; }}
.prop-cat {{ font-family:'DM Mono',monospace; font-size:8px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:#555; display:block; margin-bottom:3px; }}
.prop-tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; min-width:100px; display:inline-block; }}
.valores {{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; }}
.val {{ font-family:'DM Mono',monospace; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px; border:1px solid; max-width:220px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.val.base {{ color:#60a5fa; background:rgba(96,165,250,.1); border-color:rgba(96,165,250,.25); }}
.val.cand {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.25); }}
.arrow {{ color:#333; font-size:10px; }}

.side-by-side {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; padding:0 26px 26px; }}
.side-by-side .tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; letter-spacing:.2em; text-transform:uppercase; font-weight:700; display:block; margin-bottom:8px; }}
.side-by-side img {{ width:100%; border-radius:8px; border:1px solid var(--border); }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Informe de Regresión Visual</h1>
  <div class="meta"><span class="dot"></span> Tamaño, posición, tipografía, color, visibilidad, apilamiento, interactividad, recorte y contenido — por elemento · tolerancia {umbral}px</div>
  {secciones}
</div>
<script>
function resaltar(pagina, idx) {{
  const datos = window.__diffs[pagina][idx];
  document.querySelectorAll('.diff-row[data-pagina="' + pagina + '"]').forEach(el => el.classList.remove('activo'));
  document.querySelector('.diff-row[data-pagina="' + pagina + '"][data-idx="' + idx + '"]').classList.add('activo');

  const img = document.getElementById('img-diff-' + pagina);
  const canvas = document.getElementById('canvas-' + pagina);
  if (!datos.rect || !datos.rect.w || !img.naturalWidth) return;

  const scaleX = img.clientWidth / img.naturalWidth;
  const scaleY = img.clientHeight / img.naturalHeight;
  const x = datos.rect.x * scaleX, y = datos.rect.y * scaleY;
  const w = datos.rect.w * scaleX, h = datos.rect.h * scaleY;

  canvas.width = img.clientWidth; canvas.height = img.clientHeight;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = 'rgba(250,204,21,.15)'; ctx.fillRect(x, y, w, h);
  ctx.strokeStyle = '#facc15'; ctx.lineWidth = 3; ctx.setLineDash([6, 3]); ctx.strokeRect(x, y, w, h);
  ctx.setLineDash([]);
  const label = datos.elemento || 'DIFF';
  ctx.font = 'bold 11px DM Mono, monospace';
  const tw = ctx.measureText(label).width + 10;
  const ly = y > 22 ? y - 22 : y + h + 4;
  ctx.fillStyle = '#facc15'; ctx.fillRect(x, ly, tw, 18);
  ctx.fillStyle = '#000'; ctx.fillText(label, x + 5, ly + 13);

  document.getElementById('scroll-' + pagina).scrollTo({{top: Math.max(0, y - 60), behavior: 'smooth'}});
}}
</script>
</body>
</html>"""

SECCION = """<div class="card">
  <div class="card-head">
    <div><span class="tag">// {pagina}</span><h2>{titulo}</h2></div>
    <span class="badge {clase}">{estado}</span>
  </div>

  <div class="panel-diff">
    <div>
      <span class="tag">Diferencias marcadas por elemento</span>
      <div class="img-checker" id="scroll-{pagina}">
        <div class="img-wrap">
          <img id="img-diff-{pagina}" src="{diff}">
          <canvas id="canvas-{pagina}"></canvas>
        </div>
      </div>
      {hint}
    </div>
    <div class="diff-panel">
      <span class="tag">Diferencias detectadas ({cantidad})</span>
      <div class="diff-list">{filas_css}</div>
    </div>
  </div>

  <div class="side-by-side">
    <div><span class="tag">Versión base — esperado</span><img src="{base}"></div>
    <div><span class="tag">Versión candidata — actual</span><img src="{candidata}"></div>
  </div>
</div>"""

CATEGORIA_LABELS = {
    "tamano": "Tamaño",
    "posicion": "Posición",
    "tipografia": "Tipografía",
    "color": "Color",
    "visibilidad": "Visibilidad",
    "apilamiento": "Apilamiento",
    "interactividad": "Interactividad",
    "recorte": "Recorte",
    "contenido": "Contenido",
    "ausente": "Ausente",
    "nuevo": "Nuevo",
}

FILA_CAMBIO = """<div class="diff-row {clickeable}" data-pagina="{pagina}" data-idx="{idx}" {onclick}>
  <div class="fila-head"><span class="num-badge">{numero}</span><span class="el-tag">{elemento}</span>{badges}</div>
  {detalle}
</div>"""

FILA_AUSENTE = """<div class="diff-row" data-pagina="{pagina}" data-idx="{idx}">
  <div class="fila-head"><span class="num-badge">—</span><span class="el-tag">{elemento}</span><span class="tipo-tag ausente">Ausente</span></div>
  <span class="prop-tag">{descripcion}</span>
</div>"""


def _badges(categorias):
    return "".join(
        f'<span class="tipo-tag {cat}">{CATEGORIA_LABELS.get(cat, cat)}</span>' for cat in categorias
    )


def _detalle_cambios(cambios):
    filas = "".join(
        f'<div class="prop-row"><span class="prop-cat">{CATEGORIA_LABELS.get(c["categoria"], c["categoria"])} · {c["propiedad"]}</span>'
        f'<div class="valores"><span class="val base">{c["base"]}</span><span class="arrow">→</span>'
        f'<span class="val cand">{c["candidata"]}</span></div></div>'
        for c in cambios
    )
    return filas


def _fila(pagina, idx, d):
    if d["tipo"] == "ausente":
        return FILA_AUSENTE.format(pagina=pagina, idx=idx, elemento=d["elemento"], descripcion=d["descripcion"])

    detalle = _detalle_cambios(d["cambios"]) if d["cambios"] else \
        f'<span class="prop-tag">{d.get("descripcion", "")}</span>'
    clickeable = "clickeable" if d["rect"] else ""
    onclick = f"onclick=\"resaltar('{pagina}',{idx})\"" if d["rect"] else ""

    return FILA_CAMBIO.format(
        pagina=pagina, idx=idx, numero=d.get("numero", "—"), elemento=d["elemento"],
        badges=_badges(d["categorias"]), detalle=detalle, clickeable=clickeable, onclick=onclick,
    )


def generar(resultados, capturas_base, capturas_candidata):
    os.makedirs(config.DIR_INFORME, exist_ok=True)
    dir_imagenes = os.path.join(config.DIR_INFORME, "imagenes")
    os.makedirs(dir_imagenes, exist_ok=True)

    secciones = []
    mapa_diffs_js = {}

    for resultado in resultados:
        pagina = resultado.pagina
        nombres = {}
        for etiqueta, origen in (
            ("base", capturas_base[pagina]["screenshot"]),
            ("candidata", capturas_candidata[pagina]["screenshot"]),
            ("diff", resultado.imagen_diff),
        ):
            destino = f"imagenes/{pagina}_{etiqueta}.png"
            shutil.copy(origen, os.path.join(config.DIR_INFORME, destino))
            nombres[etiqueta] = destino

        diffs = resultado.diferencias
        mapa_diffs_js[pagina] = diffs
        filas_css = "".join(_fila(pagina, i, d) for i, d in enumerate(diffs)) or \
            '<div class="css-empty">Sin diferencias detectadas</div>'
        hint = '<div class="hint">↗ Click en una diferencia de la lista para ubicarla sobre la imagen</div>' if diffs else ""

        secciones.append(SECCION.format(
            pagina=pagina, titulo=pagina.capitalize(),
            clase="falla" if resultado.tiene_diferencias else "ok",
            estado="Diferencias detectadas" if resultado.tiene_diferencias else "Sin cambios",
            cantidad=len(diffs),
            filas_css=filas_css, hint=hint, **nombres,
        ))

    html = PLANTILLA.format(umbral=config.UMBRAL_GEOMETRIA_PX, secciones="\n".join(secciones))
    html = html.replace(
        "<script>",
        f"<script>\nwindow.__diffs = {json.dumps(mapa_diffs_js, ensure_ascii=False)};\n",
        1,
    )

    salida = os.path.join(config.DIR_INFORME, "index.html")
    with open(salida, "w", encoding="utf-8") as archivo:
        archivo.write(html)
    return salida
