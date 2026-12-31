"""Base de los generadores de claves con figuras. Un generador por obra: claves/<carpeta>.py.
Lee el PDF de la biblioteca sin modificarlo y escribe muestra/<carpeta>/ (datos.js y pag/). La pantalla es muestra/index.html.

    from comun import Obra
    o = Obra('9506e8b1', 'maldaner2015', 'Dichotomius, grupo speciosus', 'Maldaner et al. 2015', folio=-548)
    o.clave('Especies', [(4, 50, 312)])                  # zonas (página del PDF, y0, y1[, x0, x1]) en orden de lectura
    o.lamina(3, {'A': (55, 160, 320, 570), ...})         # paneles; las cajas salen de: python comun.py paneles <sha> <página>
    o.guardar()

Todas las coordenadas son puntos del PDF desde arriba a la izquierda; las páginas, las del PDF desde 1."""
import csv, json, re, shutil, sys, tempfile
from pathlib import Path
import numpy as np
import pymupdf

RAIZ = Path('biblioteca')
MUESTRA = Path(__file__).resolve().parent.parent / 'muestra'
REVISION = Path(tempfile.gettempdir()) / 'gabinete_revision'
CURSIVAS = set()   # fuentes en cursiva cuyo nombre no lo dice (ver Obra)
VERDE, ROJO, AZUL = (0, .55, .3), (.85, .1, .1), (.1, .3, .9)

GUION = r'[-–—‐‑‒−]'
LETRA = r'(?<![A-Za-zÀ-ÿ])[A-Za-z](?![A-Za-zÀ-ÿ])'      # sola: la «d» de «and» no es un panel
Y = r'(?:[,;]?\s*(?:&|y|e|and)(?![A-Za-z])|,|;)'
UNA = rf'\d+(?:{LETRA}|\s{LETRA}(?!\s+\d))?'
# "2A–C, F", "5, 7a y b", "13-16", "1B, 1C"
ITEM = rf'{UNA}(?:\s*{GUION}\s*(?:{UNA}|{LETRA}))?(?:\s*{Y}?\s*{LETRA}(?!\.\s*[a-z]|\s+\d)(?:\s*{GUION}\s*{LETRA})?)*'
CITA = re.compile(rf'\b(?:Figs?|FIGS?|Figures?|FIGURES?|Figuras?|figs?|figures?|figuras?)\b\.?\s*({ITEM}(?:\s*{Y}\s*(?=\d){ITEM})*)')
MENCION = re.compile(r'\b[Ff](?:igs?|igures?|iguras?|IGS?|IGURES?)\b')
NOMBRE = re.compile(r'((?:[A-Z][a-zë]+|[A-Z][a-z]{0,2}\.)(?:\s*\((?:[A-Z][a-z]+|[A-Z][a-z]{0,2}\.)\))?\s*(?:(?:cf|aff)\.\s*)?[a-zë][a-zëï-]{3,}(?:\s+(?!sp\b|new\b|nov|and\b|en\b|de\b)[a-z]{5,}(?=\s*(?:[(A-Z]|$)))?)')

# «pluto species group», «speciosus (Waterhouse) species group», «grupo de especies agenor»: ahí el epíteto es del grupo, no de la especie
GRUPO = re.compile(r"\b[a-z][a-zë-]+(?:\s*\([^)]*\))?[\s-]+(?:species[\s-]+)?(?:sub)?(?:group|complex)\b|\b(?:sub)?(?:grupo|complejo|complexo)\s+(?:de\s+esp[eé]cies\s+)?(?:d[eo]\s+)?(?:[A-Z]\S*\s+(?:\([^)]*\)\s*)?)?[a-zë-]+")
IGUAL = ' [«Same»: '


def limpio(s):
    s = re.sub(r'[\x00-\x1f\ufffd\s\u00a0\u202f\u2009]+', ' ', s.replace('ﬁ', 'fi').replace('ﬂ', 'fl'))
    return re.sub(r'\u00ad ?|(?<=[a-zà-ÿ])- (?=[a-zà-ÿ])', '', s).strip()


def abrir(sha):
    with open(RAIZ / 'indice.csv', encoding='utf-8-sig', newline='') as f:
        fila, = [r for r in csv.DictReader(f, delimiter=';') if r['sha256'].startswith(sha)]
    return pymupdf.open(RAIZ / fila['archivo'].replace('\\', '/'))


def renglones(pag, x0, y0, x1, y1):
    """Renglones de una zona; cada uno es una lista de (carácter, caja, cursiva, y de la base)."""
    chars = [(c['c'], c['bbox'], bool(s['flags'] & 2) or bool(re.search(r'Ital|Obli|\.B?I$', s['font'])) or s['font'] in CURSIVAS, c['origin'][1])
             for b in pag.get_text('rawdict')['blocks'] for l in b.get('lines', []) for s in l['spans'] for c in s['chars']
             if x0 <= (c['bbox'][0] + c['bbox'][2]) / 2 < x1 and y0 <= (c['bbox'][1] + c['bbox'][3]) / 2 < y1]
    filas = []
    for c in sorted(chars, key=lambda c: c[3]):
        if filas and abs(filas[-1][0][3] - c[3]) < 3.5: filas[-1].append(c)
        else: filas.append([c])
    return [f for f in (sorted(f, key=lambda c: c[1][0]) for f in filas) if any(c[0].strip() for c in f)]


def cajas(chars):
    """Cajas de un tramo de texto, una por renglón."""
    out = []
    for c, b, h in chars:
        if b is None or not c.strip() or c < ' ': continue
        if out and out[-1][0] == h and abs((out[-1][2] + out[-1][4]) / 2 - (b[1] + b[3]) / 2) < 5:
            q = out[-1]; q[1:] = [min(q[1], b[0]), min(q[2], b[1]), max(q[3], b[2]), max(q[4], b[3])]
        else: out.append([h, *b])
    return out


def partir(tinta, x0, y0, x1, y1, hueco, nivel=0):
    """Corte recursivo por franjas blancas: cajas en píxeles, en orden de lectura."""
    a = tinta[y0:y1, x0:x1]
    fy, fx = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    if not len(fy): return []
    y0, y1, x0, x1 = y0 + fy[0], y0 + fy[-1] + 1, x0 + fx[0], x0 + fx[-1] + 1
    a = tinta[y0:y1, x0:x1]
    for eje in (1, 0):
        lleno = np.flatnonzero(a.any(eje)); salto = np.flatnonzero(np.diff(lleno) > hueco)
        if len(salto) and nivel < 8:
            ini = [lleno[0], *lleno[salto + 1]]; fin = [*(lleno[salto] + 1), lleno[-1] + 1]
            return [c for i, f in zip(ini, fin) for c in
                    (partir(tinta, x0, y0 + i, x1, y0 + f, hueco, nivel + 1) if eje else partir(tinta, x0 + i, y0, x0 + f, y1, hueco, nivel + 1))]
    return [(x0, y0, x1, y1)]


def paneles(sha, n, hueco=3, umbral=236):
    """Propone las cajas de una lámina y las dibuja numeradas en REVISION/<sha>_<n>.png, con regla en puntos."""
    doc = abrir(sha); pag = doc[n - 1]; e = 72 / 144
    pix = pag.get_pixmap(dpi=144, colorspace=pymupdf.csGRAY)
    tinta = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width] < umbral
    tinta = tinta.copy()
    if len(pag.get_image_info()) and 'OCR' not in str(doc.metadata.get('producer')):
        for b in pag.get_text('blocks'):                    # los pies y el texto corrido no cuentan
            if len(b[4]) > 60: tinta[int(b[1] / e):int(b[3] / e) + 1, int(b[0] / e):int(b[2] / e) + 1] = False
    cs = [c for c in partir(tinta, 0, 0, pix.width, pix.height, hueco) if (c[2] - c[0]) * (c[3] - c[1]) > 900]
    REVISION.mkdir(exist_ok=True); sal = REVISION / f'{sha}_{n}.png'
    out = pymupdf.open(); q = out.new_page(width=pag.rect.width, height=pag.rect.height)
    q.insert_image(q.rect, stream=pag.get_pixmap(dpi=144).tobytes('jpg'))
    for v in range(0, int(max(q.rect.width, q.rect.height)), 50):
        q.draw_line((v, 0), (v, 5), color=AZUL); q.insert_text((v + 1, 8), str(v), fontsize=6, color=AZUL)
        q.draw_line((0, v), (5, v), color=AZUL); q.insert_text((1, v - 1), str(v), fontsize=6, color=AZUL)
    print('página', n, 'tamaño', [round(v) for v in pag.rect], 'rotación', pag.rotation)
    for i, c in enumerate(cs, 1):
        c = [round(v * e) for v in c]; print(f'{i}: ({c[0]}, {c[1]}, {c[2]}, {c[3]})')
        q.draw_rect(pymupdf.Rect(c), color=ROJO, width=.7); q.insert_text((c[0] + 2, c[1] + 9), str(i), fontsize=9, color=ROJO)
    q.get_pixmap(dpi=110).save(sal); print(sal)


class Clave:
    """Destino: otra clave de la misma obra, por su título."""
    def __init__(self, titulo): self.titulo = titulo


class Obra:
    def __init__(self, sha, carpeta, titulo, cita, folio=0, cita_re=CITA, cursivas=()):
        """folio: página del PDF menos página impresa. titulo, pie y pies: lo que va entre _guiones bajos_ sale en cursiva.
        cursivas: nombres de fuente que son cursivas y no lo dicen (guardar avisa si ningún pie tiene cursiva)."""
        CURSIVAS.update(cursivas)
        self.sha, self.carpeta, self.titulo, self.cita, self.folio, self.CITA = sha, carpeta, titulo, cita, folio, cita_re
        self.doc = abrir(sha); self.claves, self.figs, self.hojas, self.avisos, self.errores = [], {}, {}, [], []
        self.explicadas, self.giros = [], {}

    # --- Clave ---------------------------------------------------------------
    def clave(self, titulo, zonas, rotulos=None, solo_rotulos=False, margen=14, destinos=None, ajenas=(), erratas=None, figuras_de=None, menu=None, va_en=None, avisos_va=None):
        """zonas: [(página, y0, y1[, x0, x1])] en orden de lectura; una por columna. Lo anterior al primer paso no se activa.
        rotulos: {(página, y): n} renglones que empiezan una alternativa del paso n y que el patrón no reconoce; n=None: no es rótulo.
                 Con dos columnas en la misma y: {(página, y, x): n}.
        solo_rotulos: no buscar rótulos por patrón (para OCR malo).
        avisos_va: {(paso, alternativa): 'texto'}: el destino se corrigió frente a lo impreso y la pantalla lo dice.
        destinos: {(paso, alternativa desde 0): 7 | 'Taxón' | Clave('título') | ('Taxón', ['2A', '3']) | None}. None: no lleva a nada, explicado.
        ajenas: textos de citas a figuras de otras obras, que no se enlazan.
        erratas: {(paso, '30B') o (paso, alternativa, '30B'): ('31B', 'explicación')}; sirve también si la 30B no existe: abre la que corresponde y avisa. La página no se cambia.
        figuras_de: {'1': '1a'} para citas cuyo número no es la clave de la figura (o mal leídas por el OCR: {'31': '3I'}).
        va_en: {(paso, alternativa): (página, x0, y0, x1, y1)} caja del número de destino cuando el OCR no lo leyó en ningún renglón."""
        rotulos, destinos, erratas, figuras_de = dict(rotulos or {}), dict(destinos or {}), erratas or {}, figuras_de or {}
        k, pasos, alt, usados = len(self.claves), [], None, set()
        for i, z in enumerate(zonas):
            n, y0, y1, x0, x1 = (*z, 0, 9999)[:5] if len(z) == 3 else z
            pag = self.doc[n - 1]; filas = renglones(pag, x0, y0, x1, y1)
            if not filas: raise SystemExit(f'zona sin texto: {z}')
            h = f'{n}k{k}z{i}'
            vis = lambda f: [c for c in f if c[0].strip() and c[0] >= ' ']
            caja = lambda f: [min(c[1][0] for c in vis(f)), min(c[1][1] for c in vis(f)), max(c[1][2] for c in vis(f)), max(c[1][3] for c in vis(f))]
            cs = [caja(f) for f in filas]; izq = min(c[0] for c in cs)
            self.hojas[h] = [izq - 8, min(c[1] for c in cs) - 6, max(c[2] for c in cs) + 8, max(c[3] for c in cs) + 6]
            for f, c in zip(filas, cs):
                t = limpio(''.join(x[0] for x in f)); num = 'no'
                for r in rotulos:
                    if r[0] == n and c[1] - 1 <= r[1] <= c[3] + 1 and (len(r) == 2 or c[0] - 3 <= r[2] <= c[2]) and r not in usados:
                        num = rotulos[r]; usados.add(r); break
                if num == 'no':
                    num = None
                    if not solo_rotulos and c[0] < izq + margen:
                        m = re.match(rf"(\d{{1,3}})\s*[a-c]?\s*['’‘′´`ʹ\"”″]*\s*(?:\([^)]{{1,8}}\)|{GUION}|\.|\s|$)", t)
                        if m and (not pasos or int(m[1]) in (pasos[-1]['n'], pasos[-1]['n'] + 1)): num = int(m[1])
                        elif pasos and re.match(rf"(?:{GUION}|['’′])(?:\s|$|\.|[A-Z])", t): num = pasos[-1]['n']
                if num is not None:
                    if not pasos or pasos[-1]['n'] != num: pasos.append({'n': num, 'de': 0, 'alt': []})
                    alt = {'cajas': [], 'chars': []}; pasos[-1]['alt'].append(alt)
                if alt is None: continue
                if alt['cajas'] and alt['cajas'][-1][0] == h:
                    q = alt['cajas'][-1]; q[1:] = [min(q[1], c[0]), min(q[2], c[1]), max(q[3], c[2]), max(q[4], c[3])]
                else: alt['cajas'].append([h, *c])
                alt['chars'] += [(' ', None, h)] + [(x[0] if x[0] >= ' ' and x[0] != '\xad' else '\x01', x[1], h) for x in f]
        for r in set(rotulos) - usados: self.errores.append(f'{titulo}: rótulo sin renglón {r}')
        for p in pasos:
            for j, a in enumerate(p['alt']):
                ch = a.pop('chars'); t = ''.join(c[0] for c in ch); a['texto'] = limpio(t.replace('\x01', ''))
                t = re.sub(r'[\u00a0\u202f\u2009]', ' ', t)
                a['citas'], hechas = [], []
                for m in self.CITA.finditer(t):
                    if any(limpio(m[0]).startswith(limpio(x)) or limpio(x) in limpio(m[0]) for x in ajenas):
                        self.explicadas.append(f'{titulo} {p["n"]}: de otra obra, {limpio(m[0])}'); hechas.append(m.start()); continue
                    hechas.append(m.start()); num = None
                    if x := re.match(r'\W{0,3}(?:and|y|e)?\W{0,2}\d+\s?[A-Za-z]\b', t[m.end():]): self.avisos.append(f'{titulo} {p["n"]}: ¿cita cortada? {limpio(m[0])} | {limpio(x[0])}')
                    for q in re.finditer(rf'(?:(\d+)\s?)?({LETRA})?(?:\s*{GUION}\s*(?:(\d+)\s?)?({LETRA})?)?', m[1]):
                        if not (q[1] or q[2]) or q[2] in ('y', 'e') and not q[1] and m[1][q.end():q.end() + 1] == ' ': continue
                        num = int(q[1]) if q[1] else num
                        i0, i1 = m.start(1) + q.start(), m.start(1) + q.end()
                        while t[i1 - 1] == ' ': i1 -= 1
                        fs = [('L', num, q[2].upper(), (q[4] or q[2]).upper())] if q[2] and not (q[3] and int(q[3]) != num) else [('N', num, int(q[3] or num))]
                        if q[2] and q[3] and int(q[3]) != num and q[4] and q[4].upper() == q[2].upper(): fs = [('L', v, q[2].upper(), q[2].upper()) for v in range(num, int(q[3]) + 1)]   # «5A–6A»
                        a['citas'].append({'pos': i0, 'figs': fs, 'cajas': cajas(ch[i0:i1]), 'crudo': limpio(t[i0:i1])})
                a['sueltas'] = [limpio(t[m.start():m.start() + 40]) for m in MENCION.finditer(t) if m.start() not in hechas]
                a['va'], i0, i1 = None, len(t), len(t)
                fin = re.search(r'(?:[.…·•_]\s*|\s)(\d{1,3})\s*\.?[\s\x01]*$', t)
                guia = list(re.finditer(r'(?:[.…·•_]\s?){3,}|…+|\x01', t)); ini = guia[-1].end() if guia else max(0, len(t) - 110)
                if fin: a['va'], i0, i1 = {'paso': int(fin[1])}, fin.start(1), fin.end(1)
                else:
                    ms = [m for m in NOMBRE.finditer(t, ini) if limpio(m[0])[:3] not in ('Fig', 'The')]
                    if ms: m = ms[0] if guia else ms[-1]; a['va'], i0, i1 = {'taxon': limpio(m[1])}, m.start(1), m.end(1)
                    elif guia and re.match(r'\s*[A-Z]', t[ini:]):
                        m = re.match(r'\s*([^,(\d]+)', t[ini:]); a['va'], i0, i1 = {'taxon': limpio(m[1])}, ini, ini + m.end()
                if (p['n'], j) in destinos:
                    d = destinos.pop((p['n'], j)); figs = None
                    if isinstance(d, tuple): d, figs = d
                    if isinstance(d, str) and (m := re.search(r'\s+'.join(map(re.escape, d.split())), t)): i0, i1 = m.span()
                    elif i0 == len(t): i0 = max(ini if guia else 0, len(t) - 40)
                    if d is None: a['va'] = None; self.explicadas.append(f'{titulo} {p["n"]}.{j}: sin destino')
                    else: a['va'] = {'paso': d} if isinstance(d, int) else {'titulo': d.titulo} if isinstance(d, Clave) else {'taxon': d}
                    if figs is not None: a['va']['figs'] = figs
                    if d is None: a['nada'] = True
                    if isinstance(d, int) and not fin:                       # el OCR se saltó el número: va al final del último renglón
                        q = a['cajas'][-1]; ult = [c[1] for c in ch if c[1] and c[2] == q[0]][-1]; der = self.hojas[q[0]][2] - 8
                        a['va']['cajas'] = [[q[0], der - 8, ult[1], der, ult[3]]]; q[3] = max(q[3], der)
                    if (p['n'], j) in (va_en or {}):
                        n, *b = va_en[p['n'], j]; h = a['cajas'][-1][0]; q = a['cajas'][-1]; H = self.hojas[h]
                        if int(h.split('k')[0]) != n: raise SystemExit(f'va_en {p["n"]}.{j}: no está en la página {n}')
                        a['va']['cajas'] = [[h, *b]]; q[3], q[4] = max(q[3], b[2]), max(q[4], b[3]); H[2], H[3] = max(H[2], b[2] + 8), max(H[3], b[3] + 6)
                if a['va']: a['va'].update(cajas=a['va'].get('cajas') or cajas(ch[i0:i1]) or cajas(ch[-12:]), pos=i0)
        for (n, j), x in (avisos_va or {}).items():
            next(p for p in pasos if p['n'] == n)['alt'][j]['va']['aviso'] = x; self.explicadas.append(f'{titulo} {n}.{j}: destino corregido. {x}')
        for d in destinos: self.errores.append(f'{titulo}: destino para un paso inexistente {d}')
        self.claves.append({'titulo': titulo, 'grupo': None, 'menu': menu or titulo, 'pasos': pasos, 'erratas': erratas, 'alias': figuras_de})

    # --- Figuras -------------------------------------------------------------
    def pie(self, n, num=None):
        """Pie de la figura num (o el primero) en la página n: [(carácter, cursiva)]."""
        pag = self.doc[n - 1]; bs = [b for b in pag.get_text('blocks') if re.match(r'\s*(?:Fig|FIG|Lám|Plate)\w*\.?\s*\d+', b[4])]
        if num is not None: bs = [b for b in bs if re.match(rf'\s*\w+\.?\s*{num}(?!\d)', b[4])] or bs
        if not bs: return []
        b = bs[0]; out = []
        for f in renglones(pag, b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1): out += [(c[0], c[2]) for c in f] + [(' ', out[-1][1] if out else False)]
        return out

    @staticmethod
    def tramos(cs):
        out = []
        for c, q in cs:
            if c < ' ' : c = ' '
            if out and (out[-1][1] == q or not c.strip()): out[-1][0] += c
            else: out.append([c, q])
        junta = lambda s: re.sub(r'\xad\s*', '', re.sub(r'\s+', ' ', s.replace('ﬁ', 'fi').replace('ﬂ', 'fl')))
        return [[junta(x), bool(q)] for x, q in out if x.strip()]

    def lamina(self, n, cajas_=None, num=None, pie=None, caja=None, pies=None):
        """Figura compuesta en la página n. cajas_: {'A': caja, ...} da las figuras '3A'…; {'13': caja, ...} da '13'…
        num: número de la figura (si falta, sale del pie). caja: la figura entera (si falta, sale de sus imágenes).
        pie: texto del pie si el PDF no lo entrega bien. pies: {'A': texto} para un panel."""
        marcado = lambda s: [(c, i % 2 == 1) for i, x in enumerate(s.split('_')) for c in x]
        cs = marcado(pie) if pie else self.pie(n, num); plano = ''.join(c for c, _ in cs)
        m = re.match(rf'\s*\w+\.?\s*(\d+)(?:\s*{GUION}\s*(\d+))?[a-zA-Z]?\s*[.:)]?\s*', plano)
        if num is None and not m: raise SystemExit(f'página {n}: sin pie; indicar num y pie')
        cab = m.end() if m else 0; entera = str(num if num is not None else f'{m[1]}–{m[2]}' if m[2] else m[1])
        if caja is None:
            ims = [pymupdf.Rect(i['bbox']) for i in self.doc[n - 1].get_image_info()]
            ims = [r for r in ims if r.width > 4 and r.height > 4] or [pymupdf.Rect(d['rect']) for d in self.doc[n - 1].get_drawings()]
            if cajas_: ims = [pymupdf.Rect(c) for c in cajas_.values()]
            if not ims: raise SystemExit(f'página {n}: sin imágenes; indicar caja')
            r = ims[0]
            for x in ims[1:]: r = r | x
            caja = [r.x0, r.y0, r.x1, r.y1]
        limpia = self.doc[n - 1].rect
        ajusta = lambda c: [max(0, c[0] - 1), max(0, c[1] - 1), min(limpia.width, c[2] + 1), min(limpia.height, c[3] + 1)]
        self._fig(entera, n, ajusta(caja), self.tramos(cs[cab:]))
        # Marcas de panel en el pie: "(A)", "(A–C)", "A.", "a,", "13)", "35-36)"
        marcas = []
        for q in re.finditer(rf'(?<![\w.])\(?((?:\d+|[A-Za-z])(?:(?:\s*(?:{GUION}|,|&)\s*|\s+(?:y|and|e)\s+)(?:\d+|[A-Za-z]))*)\s*[).:,]?(?=\s|$)', plano[cab:]):
            ks = []
            for u in re.finditer(rf'(\d+|[A-Za-z])(?:\s*{GUION}\s*(\d+|[A-Za-z]))?', re.sub(r'\s(?:y|and|e)\s', ',', q[1])):
                a, b = u[1].upper(), (u[2] or u[1]).upper()
                if a.isdigit() and b.isdigit(): ks += [str(v) for v in range(int(a), int(b) + 1)] if int(b) - int(a) < 60 else []
                elif len(a) == len(b) == 1 and not a.isdigit() and not b.isdigit(): ks += [chr(v) for v in range(ord(a), ord(b) + 1)]
            letra = cab + q.start(1)
            if q[0].strip() in tuple('aeoy') or re.fullmatch(r'[A-Z]\.', q[0]) and cs[letra][1]: continue     # palabra suelta, o género abreviado en cursiva
            if re.fullmatch(r'\W*(?:1[789]|20)\d\d\W*', q[0]): continue                                       # un año
            if ks and not re.search(r'\b[Ff]igs?\.?\s*$|\b[Ff]igures?\s*$', plano[:cab + q.start()]): marcas.append((cab + q.start(), cab + q.end(), ks, q[0]))
        fuerte = [q for q in marcas if re.search(r'[()]', q[3])]        # si hay marcas con paréntesis, solo esas
        if len(fuerte) > 1: marcas = fuerte
        base, i = '', None
        for l, c in (cajas_ or {}).items():
            l = str(l); clave = l if l.isdigit() else f'{entera}{l.upper()}'
            if pies and l in pies: tr, i = self.tramos(marcado(pies[l])), None
            else:
                i = next((i for i, q in enumerate(marcas) if l.upper() in q[2]), None)
                if i is None: tr = self.tramos(cs[cab:]); self.avisos.append(f'figura {clave}: sin marca propia en el pie, lleva el pie entero')
                else:
                    fin = next((q[0] for q in marcas[i + 1:]), len(cs)); tr = self.tramos(cs[cab:marcas[0][0]] + cs[marcas[i][1]:fin])
                    if tr: tr[-1][0] = tr[-1][0].rstrip(' ,;(')
            if i is not None:                                           # «Same, C. x»: se añade a qué se refiere
                propio = self.tramos(cs[marcas[i][1]:fin])
                if re.match(r'\W*(?:Same|Idem|Ídem|Igual)\b', ''.join(x[0] for x in propio)):
                    if base: tr = tr + [[IGUAL, False], *base, [']', False]]
                elif propio: base = [list(x) for x in propio]; base[0][0] = base[0][0].lstrip(' ,;(.'); base[-1][0] = base[-1][0].rstrip(' ,;(.')
            self._fig(clave, n, ajusta(c), tr)

    def _fig(self, k, n, caja, pie):
        if k in self.figs: self.errores.append(f'figura {k} repetida (páginas {self.figs[k]["p"]} y {n})')
        self.figs[k] = {'p': n, 'caja': caja, 'pie': pie}

    def girar(self, n, grados):
        """Lámina apaisada: se muestra girada (90, 180 o 270). Las cajas se siguen dando sobre la página sin girar."""
        self.giros[n] = grados

    # --- Salida --------------------------------------------------------------
    def _resolver(self, cita, c, paso):
        cl, out = c['alias'], []
        if cita['crudo'] in cl: return [cl[cita['crudo']]] if isinstance(cl[cita['crudo']], str) else cl[cita['crudo']]
        for f in cita['figs']:
            if f[0] == 'L': out += [f'{f[1]}{chr(v)}' for v in range(ord(f[2]), ord(f[3]) + 1)]
            else:
                for v in range(f[1], f[2] + 1):
                    if str(v) in self.figs: out.append(str(v)); continue
                    r = next((k for k in self.figs if (m := re.fullmatch(r'(\d+)–(\d+)', k)) and int(m[1]) <= v <= int(m[2])), str(v))
                    if r not in out: out.append(r)
        return out

    def guardar(self, habitus=r'habitus|hábito|dorsal|distribution|distribuci|distribui|\bmap', max_habitus=6, paneles=False):
        """Enlaza, comprueba, escribe y dibuja la revisión. habitus: palabras del pie que hacen de una figura la del taxón.
        paneles: para el taxón, los paneles que lo nombran y no la lámina entera (láminas con varias especies)."""
        for n in range(1, len(self.doc) + 1):                            # figuras enteras que faltan, por si el texto o el taxón las piden
            pag = self.doc[n - 1]
            for b in pag.get_text('blocks'):
                m = re.match(rf'\s*(?:Fig|FIG)\w*\.?\s*(\d+)(?:\s*{GUION}\s*(\d+))?(?![\d,])', b[4])
                if not m or not pag.get_image_info(): continue
                k = f'{m[1]}–{m[2]}' if m[2] else m[1]
                if k not in self.figs and len(b[4]) > 25 and not any(f['p'] == n and k in q for q, f in self.figs.items()):
                    ims = [pymupdf.Rect(i['bbox']) for i in pag.get_image_info() if i['bbox'][3] <= b[1] + 6] or [pymupdf.Rect(i['bbox']) for i in pag.get_image_info()]
                    otros = [q[3] for q in pag.get_text('blocks') if re.match(r'\s*(?:Fig|FIG)\w*\.?\s*\d', q[4]) and q[3] < b[1]]
                    ims = [r for r in ims if not otros or r.y0 >= max(otros) - 6] or ims
                    r = ims[0]
                    for x in ims[1:]: r = r | x
                    r = r & pag.rect; cs = self.pie(n, m[1]); q = re.match(rf'\s*\w+\.?\s*\d+(?:\s*{GUION}\s*\d+)?\s*[.:)]?\s*', ''.join(c for c, _ in cs))
                    self._fig(k, n, [r.x0, r.y0, r.x1, r.y1], self.tramos(cs[q.end() if q else 0:])); self.figs[k]['auto'] = True
        plano = {k: GRUPO.sub(' ', ''.join(x[0] for x in f['pie']).split(IGUAL)[0]) for k, f in self.figs.items()}
        orden = lambda k: 0 if re.search(r'habitus|hábito', plano[k], re.I) else 2 if re.search(r'\bmap|distribu', plano[k], re.I) else 1
        citadas, taxones, total = set(), [], 0
        titulos = [c['titulo'] for c in self.claves]
        for c in self.claves:
            nn = [p['n'] for p in c['pasos']]; T = c['titulo']; er = self.errores; e_usadas = set()
            if nn != list(range(1, len(nn) + 1)): er.append(f'{T}: numeración {nn}')
            for p in c['pasos']:
                if len(p['alt']) != 2: self.avisos.append(f'{T} {p["n"]}: {len(p["alt"])} alternativas')
                if len(p['alt']) < 2: er.append(f'{T} {p["n"]}: una sola alternativa')
                for j, a in enumerate(p['alt']):
                    for q in a['citas']:
                        q['figs'] = self._resolver(q, c, p); total += 1
                        ek = next((x for x in ((p['n'], j, q['figs'][0]), (p['n'], q['figs'][0])) if x in c['erratas']), None)
                        if ek: e = c['erratas'][ek]; e_usadas.add(ek); q['aviso'] = e[1]; q['figs'] = [e[0], *(f for f in q['figs'] if f in self.figs and f != e[0])]
                        if falta := [f for f in q['figs'] if f not in self.figs]: er.append(f'{T} {p["n"]}.{j}: cita figura que no existe {falta} ({q["crudo"]})')
                        citadas |= set(q['figs']); q.pop('crudo')
                    if s := a.pop('sueltas'): er.append(f'{T} {p["n"]}.{j}: mención sin enlazar {s}')
                    v = a['va']
                    if v is None:
                        if not a.pop('nada', 0): er.append(f'{T} {p["n"]}.{j}: sin destino: …{a["texto"][-90:]}')
                        continue
                    if 'titulo' in v:
                        if v['titulo'] not in titulos: er.append(f'{T} {p["n"]}.{j}: clave inexistente {v["titulo"]}'); a['va'] = None; continue
                        v['clave'] = titulos.index(v.pop('titulo'))
                    if v.get('paso') and v['paso'] not in nn: er.append(f'{T} {p["n"]}.{j}: salto a paso inexistente {v["paso"]}')
                    if 'taxon' in v:
                        if 'figs' not in v:
                            ep = v['taxon'].split()[-1]
                            v['figs'] = [k for k, t in plano.items() if len(v['taxon'].split()) > 1 and re.search(rf'\b{re.escape(ep)}\b', t) and re.search(habitus, t, re.I)
                                         and not ((m := re.fullmatch(r'(\d+)–(\d+)', k)) and any(str(x) in self.figs for x in range(int(m[1]), int(m[2]) + 1)))]   # si hay paneles, valen ellos
                            enteras = [k for k in v['figs'] if not re.search(r'[A-Z]$', k)]                       # la lámina entera basta
                            if paneles: enteras = [k for k in v['figs'] if k not in enteras or not any(q[:-1] == k for q in self.figs)]
                            v['figs'] = sorted(enteras or v['figs'], key=orden)[:max_habitus] or list(dict.fromkeys(f for q in a['citas'] if q['pos'] >= v['pos'] for f in q['figs']))
                        if falta := [f for f in v['figs'] if f not in self.figs]: er.append(f'{T} {p["n"]}.{j}: figura del taxón que no existe {falta}')
                        citadas |= set(v['figs']); taxones.append((T, p['n'], v['taxon'], v['figs']))
            for k, e in c['erratas'].items(): (self.explicadas if k in e_usadas else er).append(f'{T} {k}: errata → {e[0]}. {e[1]}' if k in e_usadas else f'{T}: errata sin cita {k}')
            for p in c['pasos']:
                org = [q['n'] for q in c['pasos'] for a in q['alt'] if a['va'] and a['va'].get('paso') == p['n']]
                p['de'] = org[0] if org else 0
                if p['n'] > 1 and not org: er.append(f'{T}: al paso {p["n"]} no llega ninguna alternativa')
                imp = re.match(r"\d+\s*[^\w(]*\s*\(\s*(\d+)", p['alt'][0]['texto'])       # «4(1)»: el paso de origen impreso
                if imp and int(imp[1]) not in org: self.avisos.append(f'{T}: el paso {p["n"]} dice venir del {imp[1]}, pero llega desde {org}')
                if len(org) > 1: self.avisos.append(f'{T}: al paso {p["n"]} llegan {org}')
        for k in [k for k, f in self.figs.items() if f.pop('auto', 0) and k not in citadas]: del self.figs[k]

        sal = MUESTRA / self.carpeta; shutil.rmtree(sal, ignore_errors=True); (sal / 'pag').mkdir(parents=True)
        for h, r in self.hojas.items(): self.doc[int(h.split('k')[0]) - 1].get_pixmap(dpi=220, clip=r).save(sal / f'pag/{h}.png')
        tam = {}
        lams = sorted({f['p'] for f in self.figs.values()})
        for n in lams:
            pag = self.doc[n - 1]
            if n in self.giros:
                ant = pag.rotation_matrix; pag.set_rotation(self.giros[n]); mt = pag.rotation_matrix
                for f in self.figs.values():
                    if f['p'] == n: f['caja'] = list((pymupdf.Rect(f['caja']) * ~ant * mt).normalize())
            pag.get_pixmap(dpi=200).save(sal / f'pag/{n}.jpg', jpg_quality=84); tam[n] = [pag.rect.width, pag.rect.height]
        for c in self.claves:
            c.pop('erratas'), c.pop('alias')
            for p in c['pasos']:
                for a in p['alt']:
                    a.pop('texto', None)
                    for q in a['citas']: q.pop('pos')
                    if a['va']: a['va'].pop('pos')
        obra = {'titulo': self.titulo, 'cita': self.cita, 'ancho': 0, 'alto': 0, 'tam': tam, 'laminas': lams, 'folio': self.folio, 'inicio': 1}
        red = lambda o: json.dumps(json.loads(json.dumps(o), parse_float=lambda s: round(float(s), 1)), ensure_ascii=False)
        (sal / 'datos.js').write_text(f'const OBRA={red(obra)},PAGINAS={red(self.hojas)},CLAVES={red(self.claves)},FIGS={red(self.figs)};', encoding='utf-8')
        self._revision()

        print(f'== {self.carpeta}: claves {len(self.claves)}, pasos {sum(len(c["pasos"]) for c in self.claves)}, citas enlazadas {total}, figuras {len(self.figs)}, láminas {len(lams)}, '
              f'MB {sum(f.stat().st_size for f in sal.rglob("*") if f.is_file()) / 1e6:.1f}')
        for t in taxones: print('  taxón', *t[:3], '|', ', '.join(t[3]) or 'SIN FIGURA')
        if not any(x[1] for f in self.figs.values() for x in f['pie']): self.errores.append('ningún pie tiene cursivas: indicar Obra(cursivas=…) o marcar con _guiones bajos_')
        if sin := [k for k, f in self.figs.items() if NOMBRE.search(''.join(x[0] for x in f['pie'])) and not any(x[1] for x in f['pie'])]: self.avisos.append(f'pies con posible nombre científico y sin cursiva: {", ".join(sin)}')
        for x in self.explicadas: print('  explicado', x)
        for x in self.avisos: print('  aviso', x)
        for x in self.errores: print('  ERROR', x)
        print('revisión en', REVISION / self.carpeta, '|', 'CON ERRORES' if self.errores else 'sin errores')
        if self.errores: sys.exit(1)

    def _revision(self):
        """Las hojas de la clave con sus zonas y destinos, y los recortes en hojas de contacto."""
        rev = REVISION / self.carpeta; shutil.rmtree(rev, ignore_errors=True); rev.mkdir(parents=True)
        for h, r in self.hojas.items():
            r = pymupdf.Rect(r); out = pymupdf.open(); q = out.new_page(width=r.width + 110, height=r.height)
            q.insert_image((0, 0, r.width, r.height), filename=MUESTRA / self.carpeta / f'pag/{h}.png')
            d = lambda c: pymupdf.Rect(c) - (r.x0, r.y0, r.x0, r.y0)
            for c in self.claves:
                for p in c['pasos']:
                    for j, a in enumerate(p['alt']):
                        for hh, *b in a['cajas']:
                            if hh != h: continue
                            q.draw_rect(d(b), color=(VERDE, AZUL)[j % 2], width=.6); v = a['va'] or {}
                            q.insert_text((r.width + 2, d(b).y0 + 8), f'{p["n"]}.{j} > {v.get("paso") or v.get("taxon") or ("clave " + str(v["clave"]) if "clave" in v else "NADA")}', fontsize=6.5, color=(VERDE, AZUL)[j % 2])
                        for z, col in [(b, ROJO) for x in a['citas'] for b in x['cajas']] + [(b, (.7, 0, .7)) for b in (a['va'] or {}).get('cajas', [])]:
                            if z[0] == h: q.draw_line(d(z[1:]).bl, d(z[1:]).br, color=col, width=1.4)
            q.get_pixmap(dpi=120).save(rev / f'clave_{list(self.hojas).index(h) + 1:02}.png')
        ks = sorted(self.figs, key=lambda k: (int(re.match(r'\d+', k)[0]) if k[0].isdigit() else 0, k)); C, A = 5, 200
        for i in range(0, len(ks), 20):
            out = pymupdf.open(); q = out.new_page(width=C * A, height=4 * (A + 14))
            for j, k in enumerate(ks[i:i + 20]):
                x, y = j % C * A, j // C * (A + 14); f = self.figs[k]
                q.insert_text((x + 4, y + 10), f'{k} (p. {f["p"]})', fontsize=10, color=ROJO)
                q.insert_image((x + 3, y + 14, x + A - 3, y + A + 8), stream=self.doc[f['p'] - 1].get_pixmap(dpi=100, clip=f['caja']).tobytes('jpg'))
                q.draw_rect((x, y, x + A, y + A + 14), color=(.8, .8, .8))
            q.get_pixmap(dpi=90).save(rev / f'figuras_{i // 20 + 1:02}.png')


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == 'paneles':
        for n in sys.argv[3].split(','): paneles(sys.argv[2], int(n), int(sys.argv[4]) if len(sys.argv) > 4 else 3)
    elif len(sys.argv) >= 4 and sys.argv[1] == 'texto':       # renglones con su caja, para fijar zonas y rótulos
        doc = abrir(sys.argv[2])
        for n in sys.argv[3].split(','):
            print('### página', n, [round(v) for v in doc[int(n) - 1].rect])
            for b in doc[int(n) - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []): print([round(v) for v in l['bbox']], ''.join(s['text'] for s in l['spans'])[:150])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'pagina':
        REVISION.mkdir(exist_ok=True); doc = abrir(sys.argv[2])
        for n in sys.argv[3].split(','): s = REVISION / f'{sys.argv[2]}_{n}_pagina.png'; doc[int(n) - 1].get_pixmap(dpi=110).save(s); print(s)
    else: sys.exit('uso: comun.py paneles|texto|pagina <sha> <páginas, con comas> [hueco]')
