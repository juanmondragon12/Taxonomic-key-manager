"""Preparador de claves (borrador): convierte el PDF de una clave en páginas con figuras, corrigiendo en pantalla.
    python preparar.py                 abre el editor en el navegador
Cada obra es trabajos/<id>/ (obra.pdf y obra.json). Exportar escribe coleccion/, que se abre con doble clic en index.html.
El trabajo lo hace ../claves/comun.py y la pantalla final es ../muestra/index.html; aquí solo se les pasan los datos de obra.json.
La versión web corre este mismo archivo dentro del navegador (web/motor.js) y llama a pedir(), igual que el servidor local.

obra.json:
  titulo, cita, folio (página del PDF menos página impresa), cursivas (fuentes en cursiva que no lo dicen), paneles (ver Obra.guardar)
  claves: [{titulo, zonas: [[p, x0, y0, x1, y1]] en orden de lectura, solo_inicios,
            inicios: [{p, x, y, n}]          renglón donde empieza una alternativa del paso n; n null: ahí no empieza ninguna
            cambios: {"3.0": {va: 7 | "Taxón" | {"clave": "título"} | null, figs: [...], aviso,
                              citas: {"30B": {figs: [...], aviso}}, nuevas: [{caja: [p, x0, y0, x1, y1], figs}], revisada}},
            revisados: [1, 2]}]              pasos ya mirados en la etapa Revisar; no cambia lo exportado
  laminas: [{p, num, pie, caja, paneles: [{k, caja, pie}]}]
Coordenadas en puntos del PDF desde arriba a la izquierda; páginas desde 1; alternativas desde 0."""
import contextlib, functools, io, json, mimetypes, re, shutil, sys, tempfile, threading, traceback, webbrowser, zipfile, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / 'claves'))
import comun
import portada
import pymupdf
import recortes

TRABAJOS, COLECCION, PUERTO = BASE / 'trabajos', BASE / 'coleccion', 8766
CANDADO = threading.RLock()                     # PyMuPDF no admite varios hilos, y comun guarda sus rutas en variables del módulo
VACIA = {'titulo': '', 'cita': '', 'folio': 0, 'claves': [], 'laminas': []}


class Obra(comun.Obra):
    def _resolver(self, cita, c, paso):
        """Si el panel 5A no está recortado, abre la lámina 5 entera: la clave sirve antes de recortar."""
        out = []
        for f in super()._resolver(cita, c, paso):
            if f not in self.figs and (m := re.fullmatch(r'(\d+)[A-Z]', f)):
                n = int(m[1])
                f = next((k for k in self.figs if k == m[1] or (r := re.fullmatch(r'(\d+)–(\d+)', k)) and int(r[1]) <= n <= int(r[2])), f)
            if f not in out: out.append(f)
        return out or [cita['crudo']]           # rango invertido («7–4»): queda como figura que no existe, y se corrige en pantalla


class Pagina:
    """Página del PDF que recuerda su texto y sus imágenes: comun los pide muchas veces y en obras con fotos cada lectura tarda."""
    def __init__(self, p): self.p, self.textos, self.imagenes = p, {}, None
    def __getattr__(self, k): return getattr(self.p, k)
    def get_text(self, tipo='text'):
        if tipo not in self.textos:             # rawdict sin imágenes: si no, PyMuPDF descomprime todas las fotos de la página
            self.textos[tipo] = self.p.get_text(tipo, flags=pymupdf.TEXTFLAGS_RAWDICT & ~pymupdf.TEXT_PRESERVE_IMAGES) if tipo == 'rawdict' else self.p.get_text(tipo)
        return self.textos[tipo]
    def get_image_info(self):
        if self.imagenes is None: self.imagenes = self.p.get_image_info()
        return self.imagenes


class Documento:
    def __init__(self, ruta): self.d = pymupdf.open(ruta); self.pags = {}
    def __len__(self): return len(self.d)
    def __getattr__(self, k): return getattr(self.d, k)
    def __getitem__(self, n):
        if n not in self.pags: self.pags[n] = Pagina(self.d[n])
        return self.pags[n]


documento = functools.lru_cache(maxsize=1)(Documento)          # el de la obra abierta


def alternativa(k): return tuple(map(int, k.split('.')))


def armar(pdf, obra, carpeta, destino, dibujar):
    """Corre comun.py con los datos de obra.json. Devuelve (Obra, análisis). dibujar=False: comprueba sin generar imágenes."""
    comun.CURSIVAS.clear(); comun.abrir = lambda _: documento(str(pdf))
    comun.MUESTRA, comun.REVISION = Path(destino), Path(tempfile.gettempdir()) / 'preparar_revision'
    o = Obra('', carpeta, obra['titulo'] or 'Sin título', obra['cita'], obra.get('folio') or 0, cursivas=obra.get('cursivas', ()))
    fallos, textos = [], {}
    if len({c['titulo'] for c in obra['claves']}) < len(obra['claves']): fallos.append('Hay dos claves con el mismo título.')
    for c in obra['claves']:
        if not c['zonas']: continue
        cambios, destinos, avisos = c.get('cambios', {}), {}, {}
        for k, x in cambios.items():
            if 'va' in x:
                v = comun.Clave(x['va']['clave']) if isinstance(x['va'], dict) else x['va']
                destinos[alternativa(k)] = (v, x['figs']) if isinstance(v, str) and x.get('figs') is not None else v
        n0 = len(o.claves)
        leer_clave = lambda: o.clave(c['titulo'], [(p, y0, y1, x0, x1) for p, x0, y0, x1, y1 in c['zonas']], destinos=destinos, solo_rotulos=c.get('solo_inicios', False),
                    rotulos={(r['p'], r['y'], r['x']) if r.get('x') is not None else (r['p'], r['y']): r['n'] for r in c.get('inicios', [])})
        try:
            leer_clave()
            tras = {(p['n'], j): m[1].strip() for p in o.claves[-1]['pasos'] for j, a in enumerate(p['alt']) if not a['va'] and not a.get('nada')
                    and (m := re.search(r'(?:(?:[.·•_]\s?){3,}|…)[\s.…]*([^\W\d][^.…]{2,60}\.?)$', a['texto']))}
            if tras: destinos.update(tras); o.claves.pop(); leer_clave()        # «……curvicornis complex»: en minúscula, comun no lo toma por nombre
        except SystemExit as e:
            fallos.append(f'{c["titulo"]}: {e}. Si la página es una imagen escaneada, hay que pasarle OCR al PDF antes.'); continue
        assert len(o.claves) == n0 + 1
        k = o.claves[-1]
        for p in k['pasos']:
            for j, a in enumerate(p['alt']):
                textos[c['titulo'], p['n'], j] = a['texto']; x = cambios.get(f'{p["n"]}.{j}', {})
                if x.get('aviso') and a['va']: a['va']['aviso'] = x['aviso']
                if x.get('figs') is not None and 'va' not in x and a['va'] and 'taxon' in a['va']: a['va']['figs'] = x['figs']
                for i, q in enumerate(a['citas']):
                    q['original'] = q['crudo']
                    if e := x.get('citas', {}).get(q['crudo']):
                        q['crudo'] = f'{p["n"]}.{j}.{i}'; k['alias'][q['crudo']] = e['figs']
                        if e.get('aviso'): q['aviso'] = e['aviso']
                a['citas'] = [q for q in a['citas'] if k['alias'].get(q['crudo']) != []]       # sin figuras: esa cita no se enlaza
                for i, e in enumerate(x.get('nuevas', [])):
                    h = next((h for h, r in o.hojas.items() if e['figs'] and int(h.split('k')[0]) == e['caja'][0] and h.split('k')[1].startswith(f'{n0}z')
                              and r[0] <= e['caja'][1] <= r[2] and r[1] <= e['caja'][2] <= r[3]), None)
                    if not h: fallos.append(f'{c["titulo"]} {p["n"]}.{j}: el enlace añadido quedó fuera de la zona o no tiene figuras'); continue
                    k['alias'][f'+{p["n"]}.{j}.{i}'] = e['figs']
                    a['citas'].append({'pos': 0, 'figs': [], 'cajas': [[h, *e['caja'][1:]]], 'crudo': f'+{p["n"]}.{j}.{i}', 'original': 'añadido'})
                if x.get('revisada'): a['sueltas'] = []
    for l in obra['laminas']:
        try:
            o.lamina(l['p'], {q['k']: q['caja'] for q in l.get('paneles', [])} or None, num=l.get('num') or None, pie=l.get('pie') or None, caja=l.get('caja'),
                     pies={q['k']: q['pie'] for q in l.get('paneles', []) if q.get('pie')} or None)
        except SystemExit as e: fallos.append(f'Lámina, {e}')
    sin_recorte = sorted({f'{f[1]}{chr(v)}' for c in o.claves for p in c['pasos'] for a in p['alt'] for q in a['citas'] if q['crudo'] not in c['alias']
                          for f in q['figs'] if f[0] == 'L' for v in range(ord(f[2]), ord(f[3]) + 1)} - set(o.figs))
    pix, rev = pymupdf.Page.get_pixmap, o._revision
    try:
        if not dibujar: pymupdf.Page.get_pixmap = lambda *a, **k: type('Nada', (), {'save': lambda *a, **k: None})()
        o._revision = lambda: None              # las hojas de revisión las reemplaza el editor
        with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit): o.guardar(paneles=obra.get('paneles', False))
    finally: pymupdf.Page.get_pixmap = pix
    pag = lambda cs: [[int(h.split('k')[0]), *b] for h, *b in cs]
    marca = lambda t: ''.join(f'_{x}_' if i else x for x, i in t)
    titulos = [c['titulo'] for c in o.claves]
    def pendiente(t):
        for c in sorted(titulos, key=len, reverse=True):
            if m := re.match(rf'{re.escape(c)}:? (?:al paso )?(\d+)(?:\.(\d+))?(?=[: ])', t):
                return {'clave': c, 'paso': int(m[1]), 'alt': int(m[2]) if m[2] else None, 'texto': t[m.end():].lstrip(': ') if m[2] else t[len(c):].lstrip(': ')}
        return {'texto': re.sub('indicar Obra.*', 'escribe el pie con los nombres científicos entre _guiones bajos_', t)}
    return o, {
        'claves': [{'titulo': c['titulo'], 'pasos': [{'n': p['n'], 'de': p['de'], 'alt': [
            {'texto': textos.get((c['titulo'], p['n'], j), ''), 'cajas': pag(a['cajas']), 'va': a['va'] and {**a['va'], 'cajas': pag(a['va']['cajas'])},
             'citas': [{**q, 'cajas': pag(q['cajas'])} for q in a['citas']]} for j, a in enumerate(p['alt'])]} for p in c['pasos']]} for c in o.claves],
        'figs': {k: {**f, 'pie': marca(f['pie'])} for k, f in o.figs.items()}, 'sin_recorte': sin_recorte,
        'errores': [{'texto': f} for f in fallos] + [pendiente(e) for e in o.errores], 'avisos': [pendiente(a) for a in o.avisos]}


def analizar(id, obra):
    with tempfile.TemporaryDirectory() as t: return armar(TRABAJOS / id / 'obra.pdf', obra, 'x', t, False)[1]


def exportar(id):
    """Escribe la obra en coleccion/ y rehace el visor y la lista de obras."""
    obra = leer(id); r = armar(TRABAJOS / id / 'obra.pdf', obra, id, COLECCION, True)[1]
    if not any(c['pasos'] for c in r['claves']): shutil.rmtree(COLECCION / id, ignore_errors=True); raise ValueError('todavía no hay ninguna clave leída')
    lista(id)
    visor = (BASE.parent / 'muestra/index.html').read_text(encoding='utf-8')
    assert visor.count("'vazdemello2026'") == 1, 'cambió el visor: revisar la obra por defecto'
    textos = '<script src="textos.js"></script>'         # con los textos, la pantalla final muestra el botón de idioma; en Gabinete no está
    (COLECCION / 'index.html').write_text(visor.replace("'vazdemello2026'", 'Object.keys(OBRAS)[0]').replace('<script src="obras.js">', textos + '<script src="obras.js">'), encoding='utf-8')
    shutil.copyfile(BASE / 'textos.js', COLECCION / 'textos.js')
    return {'url': f'/ver/index.html?{id}', 'carpeta': str(COLECCION), 'errores': len(r['errores'])}


def borrar(id):
    """Quita el trabajo y su clave exportada. En la web lo hace web/motor.js."""
    leer(id); documento.cache_clear(); (TRABAJOS / id / 'obra.pdf').unlink()      # primero el PDF: si Windows lo tiene en uso, falla sin haber borrado nada
    shutil.rmtree(TRABAJOS / id); shutil.rmtree(COLECCION / id, ignore_errors=True); lista()
    return {}


def huella(id):
    """Cambia si cambian el trabajo o el visor: dice si lo exportado sigue al día."""
    return zlib.crc32(b''.join(f.read_bytes() for f in (TRABAJOS / id / 'obra.json', BASE.parent / 'muestra/index.html', BASE / 'textos.js')))


def exportadas():
    try: return json.loads((COLECCION / 'obras.js').read_text(encoding='utf-8').split('=', 1)[1])
    except (OSError, IndexError, ValueError): return {}


def lista(id=None):
    """Rehace la lista de obras exportadas; `id` es la que se acaba de exportar."""
    antes = exportadas(); ids = sorted(d.parent.name for d in COLECCION.glob('*/datos.js') if (TRABAJOS / d.parent.name / 'obra.json').exists())
    (COLECCION / 'obras.js').write_text('const OBRAS=' + json.dumps({i: {'nombre': leer(i)['titulo'].replace('_', '') or i, 'v': huella(i) if i == id else antes.get(i, {}).get('v')} for i in ids}, ensure_ascii=False), encoding='utf-8')


def proponer(id, n, otra):
    with pymupdf.open(TRABAJOS / id / 'obra.pdf') as doc: return recortes.figuras(doc[n - 1], otra)


def texto(id, n):
    """Renglones de una página para seleccionarlos en pantalla: [x0, y0, x1, y1, [[trozo, cursiva], …], bloque]."""
    with pymupdf.open(TRABAJOS / id / 'obra.pdf') as doc:
        return [[*r['bbox'], [[s['text'], bool(s['flags'] & 2 or re.search('Ital|Obli', s['font']))] for s in r['spans']], i]
                for i, b in enumerate(doc[n - 1].get_text('dict', flags=pymupdf.TEXTFLAGS_TEXT)['blocks']) for r in b['lines'] if any(s['text'].strip() for s in r['spans'])]


def ficha(id):
    """Tamaño de las páginas y cuáles parecen traer la clave: varios renglones que empiezan por número o guion y otros que terminan en puntos y destino."""
    with pymupdf.open(TRABAJOS / id / 'obra.pdf') as doc:
        pags, claves, letras = [], [], 0
        for i, p in enumerate(doc, 1):
            t = p.get_text(); letras += len(t.strip()); pags.append([p.rect.width, p.rect.height])
            ini = len(re.findall(r"(?m)^\s*(?:\d{1,3}\s*[a-b]?\s*['’′.(–-]|[–—-]\s*[A-Z])", t)); fin = len(re.findall(r'(?:[.…]\s?){4,}\s*(?:\d{1,3}\b|[A-Z])', t))
            if fin >= 3 and ini >= 2: claves.append(i)
    return {'paginas': pags, 'sugeridas': claves, 'con_texto': letras > 40 * len(pags)}


def leer(id): return json.loads((TRABAJOS / id / 'obra.json').read_text(encoding='utf-8'))


def guardar(id, obra):
    if not isinstance(obra, dict) or not isinstance(obra.get('claves'), list) or not isinstance(obra.get('laminas'), list): raise ValueError('obra.json no válido')
    f = TRABAJOS / id / 'obra.json'; t = f.with_suffix('.tmp'); f.parent.mkdir(parents=True, exist_ok=True)
    t.write_text(json.dumps(obra, ensure_ascii=False, indent=1), encoding='utf-8'); t.replace(f)


def nuevo(nombre, datos):
    """Obra nueva a partir de un PDF o de una copia hecha con copia()."""
    obra, es_copia = VACIA, datos[:2] == b'PK'
    if es_copia:
        try:
            with zipfile.ZipFile(io.BytesIO(datos)) as z: datos, obra = z.read('obra.pdf'), json.loads(z.read('obra.json'))
        except (zipfile.BadZipFile, KeyError, ValueError): raise ValueError('el ZIP no es una copia de un trabajo') from None
        nombre = re.sub(r'(\.copia)?( ?\(\d+\))?\.zip$', '', nombre) + '.pdf'
    with pymupdf.open(stream=datos, filetype='pdf') as d:
        if not d.is_pdf or d.needs_pass or not len(d): raise ValueError('el archivo no es un PDF legible o tiene contraseña')
        if not es_copia:
            try: titulo, cita = portada.portada(d)
            except Exception: traceback.print_exc(); titulo = cita = ''               # es una ayuda: si falla, el PDF entra igual
            obra = {**VACIA, 'titulo': titulo, 'cita': cita}
    base = re.sub(r'[^a-z0-9]+', '-', comun.limpio(Path(nombre).stem).lower()).strip('-')[:50] or 'obra'; id = base; i = 2
    while (TRABAJOS / id).exists() or id in ('nuevo', 'trabajos'): id = f'{base}-{i}'; i += 1      # esos dos nombres son rutas
    try: guardar(id, obra); (TRABAJOS / id / 'obra.pdf').write_bytes(datos); es_copia and analizar(id, obra)     # una copia dañada no debe quedar en la lista
    except Exception: shutil.rmtree(TRABAJOS / id, ignore_errors=True); raise
    return {'id': id, 'leido': not es_copia and bool(obra['titulo'] or obra['cita'])}


def copia(id):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in ('obra.pdf', 'obra.json'): z.write(TRABAJOS / id / n, n)
    return b.getvalue()


def miniatura(id):
    """Figura para la tarjeta del trabajo: el recorte más grande (los apaisados suelen ser mapas: van de últimos) o, si no hay, la primera página."""
    cajas = [(l['p'], pymupdf.Rect(q['caja'])) for l in leer(id)['laminas'] for q in l.get('paneles', [])]
    with pymupdf.open(TRABAJOS / id / 'obra.pdf') as doc:
        n, caja = max(cajas, key=lambda x: (x[1].width < 1.3 * x[1].height, x[1].get_area()), default=(1, doc[0].rect)); z = 400 / max(1, caja.width, caja.height)
        return doc[n - 1].get_pixmap(matrix=pymupdf.Matrix(z, z), clip=caja).tobytes('jpg')


def descarga(nombre): return {'Content-Disposition': f'attachment; filename="{nombre}"'}


def responder(metodo, ruta, a, datos):
    """Respuesta a una petición: lo que va en JSON, o (bytes, tipo, cabeceras)."""
    if metodo == 'POST':
        if ruta == '/api/nuevo': return nuevo(a['nombre'], datos)
        if m := re.fullmatch(r'/api/([a-z0-9-]+)/exportar', ruta): return exportar(m[1])
        if m := re.fullmatch(r'/api/([a-z0-9-]+)/borrar', ruta): return borrar(m[1])
        if m := re.fullmatch(r'/api/([a-z0-9-]+)', ruta):
            leer(m[1]); obra = json.loads(datos); r = analizar(m[1], obra); guardar(m[1], obra); return r   # si no se puede analizar, no se guarda
        raise FileNotFoundError
    if ruta in ('/', '/textos.js'): return (BASE / ('editor.html' if ruta == '/' else 'textos.js')).read_bytes(), 'text/html' if ruta == '/' else 'text/javascript', {}
    if m := re.fullmatch(r'/ejemplo/([\w-]+\.(jpg|webp))', ruta): return (BASE / 'web/ejemplo' / m[1]).read_bytes(), f'image/{m[2].replace("jpg", "jpeg")}', {}
    if ruta == '/api/trabajos':
        hechas = exportadas()
        return [{'id': i, 'titulo': o['titulo'], 'cita': o['cita'], 'clave': any(c['zonas'] for c in o['claves']), 'recortes': sum(len(l.get('paneles', [])) for l in o['laminas']), 'revisados': sum(len(c.get('revisados', [])) for c in o['claves']),
                 'al_dia': i in hechas and hechas[i].get('v') == huella(i)}
                for i, o in ((f.parent.name, leer(f.parent.name)) for f in sorted(TRABAJOS.glob('*/obra.json')))]
    if ruta == '/coleccion.zip':
        with tempfile.TemporaryDirectory() as t: return Path(shutil.make_archive(f'{t}/claves', 'zip', COLECCION)).read_bytes(), 'application/zip', descarga('claves.zip')
    if ruta.startswith('/ver/'):
        f = (COLECCION / ruta[5:]).resolve()
        if not f.is_relative_to(COLECCION.resolve()) or not f.is_file(): raise FileNotFoundError
        return f.read_bytes(), {'.js': 'text/javascript'}.get(f.suffix) or mimetypes.guess_type(f.name)[0] or 'application/octet-stream', {}
    if m := re.fullmatch(r'/api/([a-z0-9-]+)', ruta): return {'obra': leer(m[1]), **ficha(m[1])}
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/analisis', ruta): return analizar(m[1], leer(m[1]))
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/copia', ruta): return copia(m[1]), 'application/zip', descarga(f'{m[1]}.copia.zip')
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/pagina/(\d+)', ruta):
        with pymupdf.open(TRABAJOS / m[1] / 'obra.pdf') as doc: return doc[int(m[2]) - 1].get_pixmap(dpi=min(250, int(a.get('dpi', 150)))).tobytes('jpg'), 'image/jpeg', {}
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/miniatura', ruta): return miniatura(m[1]), 'image/jpeg', {}
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/texto/(\d+)', ruta): return texto(m[1], int(m[2]))
    if m := re.fullmatch(r'/api/([a-z0-9-]+)/proponer/(\d+)', ruta): return proponer(m[1], int(m[2]), max(0, int(a.get('otra', 0))))
    raise FileNotFoundError


def pedir(metodo, url, datos=b''):
    """(código, cuerpo, tipo, cabeceras); los fallos también son una respuesta."""
    codigo, u = 200, urlsplit(url)
    try:
        with CANDADO: r = responder(metodo, unquote(u.path), {k: v[0] for k, v in parse_qs(u.query).items()}, datos)
    except FileNotFoundError: codigo, r = 404, {'error': 'no existe'}
    except (ValueError, KeyError, TypeError, IndexError, pymupdf.FileDataError) as e: traceback.print_exc(); codigo, r = 400, {'error': str(e)}
    except Exception as e: traceback.print_exc(); codigo, r = 500, {'error': f'error interno: {e}'}
    return codigo, *(r if isinstance(r, tuple) else (json.dumps(r, ensure_ascii=False).encode(), 'application/json', {}))


class Peticion(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a): pass

    def atender(self):
        yo = {f'127.0.0.1:{PUERTO}', f'localhost:{PUERTO}'}                    # otra página abierta en el navegador no puede usar el editor
        if self.headers.get('Host') not in yo or urlsplit(self.headers.get('Origin') or f'http://127.0.0.1:{PUERTO}').netloc not in yo:
            self.close_connection = True; codigo, cuerpo, tipo, cab = 403, '{"error": "origen no permitido"}'.encode(), 'application/json', {}
        else: codigo, cuerpo, tipo, cab = pedir(self.command, self.path, self.rfile.read(int(self.headers.get('Content-Length', 0))))
        with contextlib.suppress(ConnectionError):
            self.send_response(codigo); self.send_header('Content-Type', tipo + ('; charset=utf-8' if tipo.startswith('text/') else ''))
            for k, v in {'Content-Length': len(cuerpo), 'Cache-Control': 'no-cache', **cab}.items(): self.send_header(k, str(v))
            self.end_headers(); self.wfile.write(cuerpo)

    do_GET = do_POST = atender


if __name__ == '__main__':
    TRABAJOS.mkdir(exist_ok=True); COLECCION.mkdir(exist_ok=True); ThreadingHTTPServer.allow_reuse_address = False
    try: srv = ThreadingHTTPServer(('127.0.0.1', PUERTO), Peticion)
    except OSError: sys.exit(f'El puerto {PUERTO} está ocupado: quizá el editor ya está abierto en http://127.0.0.1:{PUERTO}/')
    print(f'Editor en http://127.0.0.1:{PUERTO}/ (Ctrl+C para cerrar)')
    if '--sin-ventana' not in sys.argv: webbrowser.open(f'http://127.0.0.1:{PUERTO}/')
    with contextlib.suppress(KeyboardInterrupt): srv.serve_forever()
