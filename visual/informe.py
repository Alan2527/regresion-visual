"""Informe HTML de regresión visual: diff de imagen + diferencias CSS estructurales,
con panel interactivo para resaltar cada diferencia sobre la captura.
Estética inspirada en el motor de VRT de QAVision (github.com/Alan2527/QAVision).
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
<title>Regresión Visual — Informe</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Mono:wght@400;500&family=Syne:wght@700;800&display=swap" rel="stylesheet">
<style>
:root {{ --green:#10b981; --surface:#0d0d0d; --border:#1a1a1a; --text:#e8e8e8; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ font-family:'DM Sans',sans-serif; background:#000; color:var(--text); }}
.font-title {{ font-family:'Syne',sans-serif; }}
.font-mono {{ font-family:'DM Mono',monospace; }}
.wrap {{ max-width:1280px; margin:0 auto; padding:48px 32px; }}
.kicker {{ font-family:'DM Mono',monospace; font-size:11px; color:var(--green); letter-spacing:.3em; text-transform:uppercase; font-weight:700; }}
h1 {{ font-family:'Syne',sans-serif; font-size:2.4rem; font-weight:800; margin:10px 0 6px; letter-spacing:-0.01em; }}
h1 span {{ color:#666; }}
.meta {{ font-family:'DM Mono',monospace; font-size:12px; color:#666; display:flex; align-items:center; gap:8px; margin-bottom:34px; }}
.dot {{ width:8px; height:8px; border-radius:50%; background:var(--green); }}
.card {{ background:var(--surface); border:1px solid var(--border); border-radius:16px; overflow:hidden; margin-bottom:22px; }}
.card-head {{ padding:18px 22px; border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; }}
.card-head .tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; letter-spacing:.25em; text-transform:uppercase; font-weight:700; display:block; margin-bottom:3px; }}
.card-head h2 {{ font-family:'Syne',sans-serif; font-size:17px; font-weight:700; }}
.badge {{ font-family:'DM Mono',monospace; font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; padding:6px 14px; border-radius:8px; border:1px solid; }}
.badge.ok {{ color:var(--green); background:rgba(16,185,129,.1); border-color:rgba(16,185,129,.3); }}
.badge.falla {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.3); }}
.grid-page {{ display:grid; grid-template-columns:2fr 1fr; gap:0; }}
@media (max-width:900px) {{ .grid-page {{ grid-template-columns:1fr; }} }}
.panel-diff {{ padding:20px; border-right:1px solid var(--border); }}
.img-checker {{ background-image:linear-gradient(45deg,#0a0a0a 25%,transparent 25%),linear-gradient(-45deg,#0a0a0a 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#0a0a0a 75%),linear-gradient(-45deg,transparent 75%,#0a0a0a 75%);
  background-size:16px 16px; background-position:0 0,0 8px,8px -8px,-8px 0; border-radius:10px; overflow:auto; max-height:520px; position:relative; border:1px solid var(--border); }}
.img-wrap {{ position:relative; }}
.img-wrap img {{ width:100%; display:block; }}
.img-wrap canvas {{ position:absolute; inset:0; width:100%; height:100%; pointer-events:none; }}
.hint {{ font-family:'DM Mono',monospace; font-size:9px; color:#eab308; margin-top:10px; }}
.panel-css {{ display:flex; flex-direction:column; }}
.css-list {{ overflow-y:auto; max-height:560px; }}
.css-empty {{ padding:26px; font-family:'DM Mono',monospace; font-size:11px; color:#444; text-align:center; }}
.diff-row {{ padding:14px 18px; border-bottom:1px solid #111; cursor:default; transition:.15s; }}
.diff-row.clickeable {{ cursor:pointer; }}
.diff-row.clickeable:hover {{ background:rgba(250,204,21,.05); }}
.diff-row.activo {{ background:rgba(250,204,21,.08); }}
.el-tag {{ font-family:'DM Mono',monospace; font-size:10px; font-weight:700; color:#fff; background:#000; border:1px solid var(--border); padding:2px 8px; border-radius:5px; margin-right:6px; }}
.prop-tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; }}
.valores {{ display:flex; align-items:center; gap:8px; margin-top:8px; flex-wrap:wrap; }}
.val {{ font-family:'DM Mono',monospace; font-size:10px; font-weight:700; padding:2px 8px; border-radius:5px; border:1px solid; }}
.val.base {{ color:#60a5fa; background:rgba(96,165,250,.1); border-color:rgba(96,165,250,.25); }}
.val.cand {{ color:#f87171; background:rgba(248,113,113,.1); border-color:rgba(248,113,113,.25); }}
.arrow {{ color:#333; font-size:10px; }}
.side-by-side {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; padding:20px; border-top:1px solid var(--border); }}
.side-by-side .tag {{ font-family:'DM Mono',monospace; font-size:9px; color:#666; letter-spacing:.2em; text-transform:uppercase; font-weight:700; display:block; margin-bottom:8px; }}
.side-by-side img {{ width:100%; border-radius:8px; border:1px solid var(--border); }}
.footer {{ font-family:'DM Mono',monospace; font-size:10px; color:#444; text-align:center; padding:30px 0 10px; }}
.footer a {{ color:var(--green); text-decoration:none; }}
</style>
</head>
<body>
<div class="wrap">
  <span class="kicker">Regresión Visual · Motor propio (Selenium + Pillow)</span>
  <h1>Informe de <span>Regresión</span></h1>
  <div class="meta"><span class="dot"></span> Comparación pixel a pixel + diferencias CSS estructurales · umbral {umbral}% de píxeles</div>
  {secciones}
  <div class="footer">
    Generado automáticamente · inspirado en el motor VRT de
    <a href="https://github.com/Alan2527/QAVision" target="_blank">QAVision</a>
  </div>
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
  const label = datos.propiedad || 'DIFF';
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
    <span class="badge {clase}">{estado} · {pct}% píxeles</span>
  </div>
  <div class="grid-page">
    <div class="panel-diff">
      <div class="img-checker" id="scroll-{pagina}">
        <div class="img-wrap">
          <img id="img-diff-{pagina}" src="{diff}">
          <canvas id="canvas-{pagina}"></canvas>
        </div>
      </div>
      {hint}
    </div>
    <div class="panel-css">
      <div class="css-list">{filas_css}</div>
    </div>
  </div>
  <div class="side-by-side">
    <div><span class="tag">Versión base — esperado</span><img src="{base}"></div>
    <div><span class="tag">Versión candidata — actual</span><img src="{candidata}"></div>
  </div>
</div>"""

FILA_CAMBIO = """<div class="diff-row clickeable" data-pagina="{pagina}" data-idx="{idx}" onclick="resaltar('{pagina}',{idx})">
  <span class="el-tag">{elemento}</span><span class="prop-tag">{propiedad}</span>
  <div class="valores">
    <span class="val base">base: {base}</span><span class="arrow">→</span><span class="val cand">candidata: {candidata}</span>
  </div>
</div>"""

FILA_AUSENTE = """<div class="diff-row" data-pagina="{pagina}" data-idx="{idx}">
  <span class="el-tag">{elemento}</span><span class="prop-tag">{descripcion}</span>
</div>"""


def _fila(pagina, idx, d):
    if d["tipo"] == "cambio_css":
        return FILA_CAMBIO.format(pagina=pagina, idx=idx, elemento=d["elemento"],
                                   propiedad=d["propiedad"], base=d["base"], candidata=d["candidata"])
    return FILA_AUSENTE.format(pagina=pagina, idx=idx, elemento=d["elemento"], descripcion=d["descripcion"])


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

        diffs = resultado.diferencias_css
        mapa_diffs_js[pagina] = diffs
        filas_css = "".join(_fila(pagina, i, d) for i, d in enumerate(diffs)) or \
            '<div class="css-empty">Sin diferencias estructurales de CSS</div>'
        hint = '<div class="hint">↖ Click en una diferencia para ubicarla sobre la imagen</div>' if diffs else ""

        secciones.append(SECCION.format(
            pagina=pagina, titulo=pagina.capitalize(),
            clase="falla" if resultado.supera_umbral else "ok",
            estado="Diferencias detectadas" if resultado.supera_umbral else "Sin cambios",
            pct=resultado.porcentaje_diferencia,
            filas_css=filas_css, hint=hint, **nombres,
        ))

    html = PLANTILLA.format(umbral=config.UMBRAL_PORCENTAJE, secciones="\n".join(secciones))
    html = html.replace(
        "<script>",
        f"<script>\nwindow.__diffs = {json.dumps(mapa_diffs_js, ensure_ascii=False)};\n",
        1,
    )

    salida = os.path.join(config.DIR_INFORME, "index.html")
    with open(salida, "w", encoding="utf-8") as archivo:
        archivo.write(html)
    return salida
