#!/usr/bin/env python3
"""Genera el sitio estático de verificación de carnés de Construcciones Invercol S.A.S.

Uso (desde la raíz del repositorio):
  python3 _fuente/generar.py                # regenera las páginas en la raíz del repo
  python3 _fuente/generar.py --nuevo-codigo # imprime un código aleatorio para un carné nuevo

Cada carné queda publicado en https://construcciones-invercol-sas.github.io/verificar/<codigo>/
(ese enlace es el que va en el QR). Los datos salen de _fuente/carnets.json: solo datos
no sensibles, sin foto, cédula, RH, dirección ni teléfono. GitHub Pages no publica _fuente/.
"""
import html
import json
import secrets
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAZON = 'Construcciones Invercol S.A.S.'
NIT = '901.972.917-7'
# Colores de marca: cambiar aquí para recolorear la página
COLORES = {'azul': '#1B365D', 'naranja': '#E9801B', 'gris': '#5E5E69'}
BASE_URL = '/verificar/'  # ruta del sitio en GitHub Pages
ALFABETO = '23456789abcdefghjkmnpqrstuvwxyz'  # sin 0/o, 1/l/i para evitar confusiones
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']

CSS = """
:root{--azul:AZUL;--nar:NARANJA;--gris:GRIS;--fondo:#F2F4F7;--ok:#1E8E4E;--mal:#C62828;--borde:#E1E5EC}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--gris);
  min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:24px 16px}
.tarjeta{width:100%;max-width:420px;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 6px 24px rgba(57,55,109,.12)}
.cab{background:#fff;padding:22px 20px 14px;text-align:center;border-bottom:4px solid var(--nar)}
.cab img{width:170px;height:auto}
.estado{display:flex;align-items:center;gap:12px;padding:16px 20px;color:#fff;font-weight:700;font-size:1.15rem}
.estado svg{flex:none;width:34px;height:34px}
.estado small{display:block;font-weight:400;font-size:.85rem;opacity:.92}
.ok{background:var(--ok)}.mal{background:var(--mal)}
.cuerpo{padding:20px;text-align:center}
h1{color:var(--azul);font-size:1.45rem;margin:4px 0 10px;line-height:1.25}
.cargo{display:inline-block;background:var(--nar);color:#fff;font-weight:600;font-size:.85rem;padding:5px 14px;border-radius:99px;text-transform:uppercase;letter-spacing:.02em}
dl{margin:18px 0 0;text-align:left;border-top:1px solid var(--borde)}
dl div{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--borde);font-size:.92rem}
dt{color:var(--gris)}dd{margin:0;color:var(--azul);font-weight:600;text-align:right}
.pie{background:var(--azul);color:#D3DAE6;text-align:center;padding:14px 20px;font-size:.8rem;line-height:1.5}
.pie b{color:#fff;letter-spacing:.03em}
.nota{max-width:420px;font-size:.78rem;text-align:center;margin-top:14px;line-height:1.5}
"""

def css():
    return (CSS.replace('AZUL', COLORES['azul']).replace('NARANJA', COLORES['naranja'])
            .replace('GRIS', COLORES['gris']))


ICONO_OK = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" '
            'stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m7.5 12.5 3 3 6-6.5"/></svg>')
ICONO_MAL = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round">'
             '<circle cx="12" cy="12" r="10"/><path d="m8.5 8.5 7 7m0-7-7 7"/></svg>')

JS_FECHA = """
<script>
(function(){
  var f = new Date();
  var t = f.toLocaleString('es-CO',{timeZone:'America/Bogota',day:'numeric',month:'long',year:'numeric',hour:'numeric',minute:'2-digit'});
  var el = document.getElementById('consulta'); if (el) el.textContent = t;
  var hasta = document.body.getAttribute('data-hasta');
  if (hasta && document.body.getAttribute('data-estado') === 'vigente') {
    var hoy = f.toLocaleDateString('en-CA',{timeZone:'America/Bogota'});
    if (hoy > hasta) {
      var e = document.getElementById('estado');
      e.className = 'estado mal';
      e.innerHTML = '""" + ICONO_MAL.replace("'", "\\'") + """<div>Carné vencido<small>Su vigencia terminó. No identifica a un colaborador activo.</small></div>';
      document.getElementById('dd-estado').textContent = 'Vencido';
    }
  }
})();
</script>
"""


def fecha_larga(iso):
    a, m, d = iso.split('-')
    return f'{int(d)} de {MESES[int(m) - 1]} de {a}'


def pagina(titulo, contenido, raiz, atributos=''):
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{titulo} · {RAZON}</title>
<style>{css()}</style></head>
<body{atributos}>
<main class="tarjeta">
<div class="cab"><img src="{raiz}logo.png" alt="Invercol Construcciones"></div>
{contenido}
<div class="pie"><b>{RAZON.upper()}</b><br>NIT {NIT}<br>Certificación de autenticidad de carnés</div>
</main>
<p class="nota">Esta página es emitida por {RAZON} Si los datos no coinciden con el carné que tiene en la mano, no lo acepte como válido.</p>
{JS_FECHA}
</body></html>
"""


def pagina_carnet(c):
    e = html.escape
    vigente = c['estado'] == 'vigente'
    if vigente:
        estado = f'<div id="estado" class="estado ok">{ICONO_OK}<div>Carné verificado<small>Auténtico y vigente</small></div></div>'
    else:
        estado = (f'<div id="estado" class="estado mal">{ICONO_MAL}<div>Carné revocado'
                  '<small>Este carné fue anulado y no es válido.</small></div></div>')
    filas = [
        ('Estado', '<span id="dd-estado">' + ('Vigente' if vigente else 'Revocado') + '</span>'),
        ('Proyecto', e(c['proyecto'])),
        ('Fecha de emisión', fecha_larga(c['emitido'])),
    ]
    if c.get('vigente_hasta'):
        filas.append(('Vigente hasta', fecha_larga(c['vigente_hasta'])))
    filas.append(('Fecha de verificación', '<span id="consulta">—</span>'))
    filas.append(('Código', f'<code>{e(c["codigo"].upper())}</code>'))
    dl = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in filas)
    cuerpo = f"""{estado}
<div class="cuerpo">
<h1>{e(c['nombre'])}</h1>
<span class="cargo">{e(c['cargo'])}</span>
<dl>{dl}</dl></div>"""
    atrs = f' data-estado="{e(c["estado"])}" data-hasta="{e(c.get("vigente_hasta") or "")}"'
    return pagina(('Carné verificado' if vigente else 'Carné revocado'), cuerpo, '../', atrs)


def pagina_no_encontrado(raiz):
    cuerpo = f"""<div class="estado mal">{ICONO_MAL}<div>Carné no encontrado<small>Este código no corresponde a ningún carné emitido.</small></div></div>
<div class="cuerpo"><p>El enlace o código QR escaneado no está registrado por {RAZON}
Verifique que escaneó el código impreso en el carné. Si el problema continúa, el carné no debe considerarse válido.</p></div>"""
    return pagina('Carné no encontrado', cuerpo, raiz)


def construir():
    raiz = AQUI.parent
    datos = json.loads((AQUI / 'carnets.json').read_text(encoding='utf-8'))
    # borra páginas generadas antes (carpetas de código) y las vuelve a crear
    for d in raiz.iterdir():
        if d.is_dir() and (d / '.generado').exists():
            shutil.rmtree(d)
    shutil.copy(AQUI / 'logo.png', raiz / 'logo.png')
    vistos = set()
    for c in datos['carnets']:
        cod = c['codigo']
        assert cod not in vistos, f'código repetido: {cod}'
        assert c['estado'] in ('vigente', 'revocado'), f'estado inválido en {cod}'
        for prohibido in ('cedula', 'rh', 'direccion', 'telefono', 'foto'):
            assert prohibido not in c, f'{cod}: no se publica "{prohibido}"'
        vistos.add(cod)
        (raiz / cod).mkdir()
        (raiz / cod / '.generado').write_text('')
        (raiz / cod / 'index.html').write_text(pagina_carnet(c), encoding='utf-8')
    (raiz / 'index.html').write_text(pagina_no_encontrado(''), encoding='utf-8')
    (raiz / '404.html').write_text(pagina_no_encontrado(BASE_URL), encoding='utf-8')
    print(f'{len(vistos)} carné(s) publicados')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--nuevo-codigo':
        print(''.join(secrets.choice(ALFABETO) for _ in range(10)))
    else:
        construir()
