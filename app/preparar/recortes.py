"""Propone los recortes de una página: qué figuras tiene, cuántos paneles anuncia cada pie, dónde están y qué letra lleva cada uno.
    figuras(pag) -> [{num, paneles: [{k, caja}], esperados, cuadra}]     cuadra: hay tantos recortes como paneles anuncia el pie
Junta la tinta en manchas con varios ajustes y, para cada figura, se queda con el que da tantos recortes como letras anuncia el pie.
La letra sale del orden de lectura y de un lector de rótulos: rotulos.npz, red pequeña entrenada con letras dibujadas.
Cajas en puntos del PDF; por dentro se trabaja a 144 ppp (2 píxeles por punto)."""
import re, sys
from pathlib import Path
import cv2
import numpy as np
import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'claves'))
from comun import GUION, partir

CAB = re.compile(r'\s*(?:Figs?|FIGS?|Figures?|FIGURES?|Figuras?|FIGURAS?|Plates?|PLATES?|L[aá]minas?|Abb|Est)\b\.?\s*\d')
# De mejor a peor en 53 obras aprobadas; con igual número de recortes gana la primera. c: manchas; l: además, líneas rectas; f: además, fondo propio; p: franjas
ORDEN = ['f228_5', 'l228_5', 'f200_5', 'l200_5', 'f228_1', 'f200_1', 'l200_1', 'l228_1', 'c200_1', 'c228_5', 'c200_5', 'c228_1', 'c246_1', 'c246_5', 'c200_11', 'p200_1', 'c228_11',
         'p228_1', 'c246_11', 'p200_4', 'p246_1', 'c200_19', 'p228_4', 'c246_19', 'c228_19', 'p246_4']
SIGNOS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'      # la clase 36 de la red es «no es un rótulo»
RED = [w.astype(np.float32) for w in np.load(Path(__file__).with_name('rotulos.npz')).values()]


# --- Pies ---------------------------------------------------------------------
def pies(bloques):
    """[(caja, texto)] de cada bloque que empieza por «Fig. N», con lo que lo continúa a la derecha o debajo."""
    b, out = sorted(bloques, key=lambda b: b[1]), []
    for x in b:
        if CAB.match(x[4]): out.append([list(x[:4]), x[4]])
    for q in out:
        if len(q[1].strip()) < 16:                   # «Figura 13.» suelto: el texto está al lado
            d = [x for x in b if x[0] >= q[0][2] - 2 and abs(x[1] - q[0][1]) < 8 and x[0] - q[0][2] < 60]
            if d: x = min(d, key=lambda x: x[0]); q[0] = [q[0][0], min(q[0][1], x[1]), x[2], max(q[0][3], x[3])]; q[1] += ' ' + x[4]
        for x in b:
            if CAB.match(x[4]) or x[4] in q[1]: continue
            if 0 <= x[1] - q[0][3] < 5 and min(x[2], q[0][2]) - max(x[0], q[0][0]) > .5 * (x[2] - x[0]):
                q[0] = [min(q[0][0], x[0]), q[0][1], max(q[0][2], x[2]), x[3]]; q[1] += ' ' + x[4]
    return out


def _letras(t):
    marcas = []
    m = re.match(rf'\s*\w+\.?\s*(\d+)(?:\s*{GUION}\s*(\d+))?[a-zA-Z]?\s*[.:)]?\s*', t)
    for q in re.finditer(rf'(?<![\w.])\(?((?:\d+|[A-Za-z])(?:(?:\s*(?:{GUION}|,|&)\s*|\s+(?:y|and|e)\s+)(?:\d+|[A-Za-z]))*)\s*[).:,]?(?=\s|$)', t[m.end() if m else 0:]):
        ks = []
        for u in re.finditer(rf'(\d+|[A-Za-z])(?:\s*{GUION}\s*(\d+|[A-Za-z]))?', re.sub(r'\s(?:y|and|e)\s', ',', q[1])):
            a, b = u[1].upper(), (u[2] or u[1]).upper()
            if len(a) == len(b) == 1 and not a.isdigit() and not b.isdigit(): ks += [chr(v) for v in range(ord(a), ord(b) + 1)]
        if ks and q[0].strip() not in tuple('aeoy'): marcas.append((ks, q[0]))
    if len(f := [q for q in marcas if re.search(r'[()]', q[1])]) > 1: marcas = f
    return _seguidas({k for ks, _ in marcas for k in ks}, 0)


def _seguidas(s, n):
    while chr(65 + n) in s: n += 1
    return [chr(65 + i) for i in range(n)]


def esperados(t):
    """Paneles que anuncia un pie: ['A', 'B', …], o ['290', '291', …] si la lámina reúne varias figuras; [] si no anuncia ninguno."""
    t = re.sub(r'\s+', ' ', re.sub(r'(?<=\d)\s*[\x00-\x1f\x80-\x9f]\s*(?=\d)', '–', t))
    m = re.match(r'\s*\w+\.?\s*(\d+)\s*[A-Za-z]?\s*[-–—]\s*(\d+)', t)
    if m and 0 < int(m[2]) - int(m[1]) < 60: return [str(v) for v in range(int(m[1]), int(m[2]) + 1)]
    if e := _letras(t): return e
    e = _letras(re.sub(r'^(\s*\w+\.?\s*\d+\W*)', r'\1 (A) ', t, count=1))       # «a» suelta puede ser una palabra: vale si después viene la b
    if len(e) < 2: e = _seguidas({c.upper() for c in re.findall(r'(?<![\w.])([a-zA-Z])(?![\w])', t[t.find(' ', 6):])}, 1)
    return e if len(e) > 1 else []


# --- Recortes -----------------------------------------------------------------
def area(b): return (b[2] - b[0]) * (b[3] - b[1])


def junta(bs):
    """Une las cajas que se solapan en más de la mitad de la menor."""
    b = np.array(sorted(bs, key=lambda b: -area(b))[:250], float).reshape(-1, 4); i = 0
    while i < len(b):
        w = np.minimum(b[i, 2], b[:, 2]) - np.maximum(b[i, 0], b[:, 0]); h = np.minimum(b[i, 3], b[:, 3]) - np.maximum(b[i, 1], b[:, 1])
        a = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]); m = (w > 0) & (h > 0) & (w * h > .5 * np.minimum(a, a[i])); m[i] = False
        if not m.any(): i += 1; continue
        t = m.copy(); t[i] = True; b[i] = np.r_[b[t, :2].min(0), b[t, 2:].max(0)]; b = b[~m]; i = 0
    return b.tolist()


def absorbe(bs):
    """Rótulos y escalas: la caja chica se une a la grande más cercana."""
    m = max(.12 * np.median([area(b) for b in bs if area(b) > 2500] or [1]), 900)
    base = [list(b) for b in bs if area(b) >= m]; g = [list(b) for b in base]
    if not g: return []
    for b in bs:
        if area(b) >= m: continue
        d = [max(q[0] - b[2], b[0] - q[2], 0) + max(q[1] - b[3], b[1] - q[3], 0) for q in base]; i = int(np.argmin(d))
        if d[i] <= 24: q = g[i]; g[i] = [min(q[0], b[0]), min(q[1], b[1]), max(q[2], b[2]), max(q[3], b[3])]
    return g


def filtra(bs): return [b for b in bs if min(b[2] - b[0], b[3] - b[1]) > 18 and area(b) > 900 and max((b[2] - b[0]) / (b[3] - b[1]), (b[3] - b[1]) / (b[2] - b[0])) < 12]


def papel(g):
    """Iguala el fondo: hojas grises o crema y sombras del escaneo."""
    s = cv2.resize(g, None, fx=1 / 12, fy=1 / 12, interpolation=cv2.INTER_AREA)
    p = float(np.argmax(np.convolve(np.bincount(s[s > 120], minlength=256), np.ones(5), 'same'))) if (s > 120).any() else 255.
    f = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(s, 3), np.ones((9, 9))), (0, 0), 4).astype(np.float32)
    f = cv2.resize(np.clip(f, p * .72, max(p, 1)), g.shape[::-1], interpolation=cv2.INTER_LINEAR)
    return np.clip(g / f * 255, 0, 255).astype(np.uint8)


def manchas(t, d, marcos=True):
    """Cajas de la tinta que queda a menos de d píxeles entre sí."""
    H, W = t.shape; r = (d - 1) // 2; t = t.astype(np.uint8)
    st = cv2.connectedComponentsWithStats(cv2.dilate(t, np.ones((d, d), np.uint8)) if d > 1 else t)[2][1:]; st = st[st[:, 2] * st[:, 3] > 120]
    b = np.c_[st[:, 0] + r, st[:, 1] + r, st[:, 0] + st[:, 2] - r, st[:, 1] + st[:, 3] - r].astype(float)
    if marcos and len(b):                            # marco o borde del escaneo: caja grande casi vacía que encierra otras
        a = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]); fuera = np.zeros(len(b), bool)
        for i in np.flatnonzero(a > .08 * W * H):
            dentro = (b[:, 0] >= b[i, 0]) & (b[:, 1] >= b[i, 1]) & (b[:, 2] <= b[i, 2]) & (b[:, 3] <= b[i, 3]) & (a > 3600); dentro[i] = False
            fuera[i] = st[i, 4] < .12 * a[i] and a[dentro].sum() > .25 * a[i] or a[i] > .8 * W * H
        b = b[~fuera]
    return (b / 2).tolist()


def lineas(g, b, prof=0):
    """Parte una caja por la línea recta que la cruza entera: separador fino o fotos pegadas."""
    x0, y0, x1, y1 = [int(v * 2) for v in b]; a = g[y0:y1, x0:x1].astype(np.int16); mejor = (0,)
    if min(a.shape) < 110 or prof > 5: return [b]
    for eje in (0, 1):
        q = a if eje == 0 else a.T; m = int(max(.12 * len(q), 45))
        if len(q) < 2 * m + 4: continue
        d = q[2:] - q[:-2]; s = np.maximum((d > 14).mean(1), (d < -14).mean(1)); s[:m] = 0; s[-m:] = 0; i = int(np.argmax(s))
        if s[i] > mejor[0]: mejor = (s[i], eje, (i + 1) / 2)
    if mejor[0] < .72: return [b]
    _, eje, i = mejor; A, B = list(b), list(b); A[3 if eje == 0 else 2] = B[1 if eje == 0 else 0] = b[1 if eje == 0 else 0] + i
    return lineas(g, A, prof + 1) + lineas(g, B, prof + 1)


def fondo(g, b):
    """Caja con fondo propio de color parejo (gris, negro): se separa por ese fondo."""
    x0, y0, x1, y1 = [int(v * 2) for v in b]; a = g[y0:y1, x0:x1]
    if min(a.shape) < 160: return [b]
    h = np.convolve(np.bincount(a.ravel(), minlength=256), np.ones(7), 'same'); m = int(np.argmax(h))
    if h[m] < .2 * a.size: return [b]
    t = cv2.morphologyEx((np.abs(a.astype(np.int16) - m) > 10).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    c = [[q[0] + b[0], q[1] + b[1], q[2] + b[0], q[3] + b[1]] for q in junta(absorbe(junta(manchas(t, 5, False))))]
    return c if len(c) > 1 else [b]


def variantes(g, bloques, W, H):
    """{nombre: cajas}: la misma página recortada con cada ajuste de ORDEN."""
    C, n, m = {}, papel(g), np.zeros(g.shape, bool)
    for b in bloques:                                # los pies y el texto corrido no cuentan
        if len(b[4]) > 60 and area(b) < .5 * W * H: m[max(0, int(b[1] * 2)):int(b[3] * 2) + 1, max(0, int(b[0] * 2)):int(b[2] * 2) + 1] = True
    for u in (200, 228, 246):
        t = n < u; t[m] = False
        for d in (1, 5, 11, 19):
            b = C[f'c{u}_{d}'] = filtra(junta(absorbe(junta(manchas(t, d)))))
            if d < 11 and u < 246:
                partes = [lineas(n, x) for x in b]; C[f'l{u}_{d}'] = [y for e in partes for y in e]
                C[f'f{u}_{d}'] = filtra([y for x, e in zip(b, partes) for y in (e if len(e) > 1 else fondo(n, x))])
        for h in (1, 4): C[f'p{u}_{h}'] = filtra(absorbe(junta([[v / 2 for v in map(int, c)] for c in partir(t, 0, 0, g.shape[1], g.shape[0], h)])))
    return C


# --- Letras -------------------------------------------------------------------
def lectura(bs, a=0):
    """Orden de lectura por filas (a=1: por columnas). Comparten fila si se solapan en más de la mitad de la menor."""
    p, filas = 1 - a, []
    for b in sorted(bs, key=lambda b: b[p]):
        for f in filas:
            if min(b[p + 2], f[0][p + 2]) - max(b[p], f[0][p]) > .5 * min(b[p + 2] - b[p], f[0][p + 2] - f[0][p]): f.append(b); break
        else: filas.append([b])
    return [b for f in filas for b in sorted(f, key=lambda b: b[a])]


def norma(m):
    """Glifo a 24 × 24, sin deformarlo."""
    h, w = m.shape; e = 20 / max(h, w); r = cv2.resize(m.astype(np.float32), (max(1, round(w * e)), max(1, round(h * e))), interpolation=cv2.INTER_AREA)
    o = np.zeros((24, 24), np.float32); y, x = (24 - r.shape[0]) // 2, (24 - r.shape[1]) // 2; o[y:y + r.shape[0], x:x + r.shape[1]] = r; return o


def rotulos(g):
    """Lo que puede ser rótulo, oscuro o claro: cajas y, para cada signo, cuánto más probable es que «no es rótulo»."""
    B, X, gi, loc = [], [], g.astype(np.int16), cv2.blur(g, (61, 61)).astype(np.int16)
    for t in (g < 110, (g > 215) & (loc < 205), gi < loc - 55):
        _, lab, st, _ = cv2.connectedComponentsWithStats(t.astype(np.uint8), connectivity=8)
        for i in np.flatnonzero((st[:, 3] >= 9) & (st[:, 3] <= 60) & (st[:, 2] >= 2) & (st[:, 2] <= 60) & (st[:, 4] >= .12 * st[:, 2] * st[:, 3]) & (st[:, 4] >= 16)):
            if i: x, y, w, h, _ = st[i]; B.append([x, y, x + w, y + h]); X.append(norma(lab[y:y + h, x:x + w] == i))
    if not B: return np.zeros((0, 4)), np.zeros((0, 36))
    x = np.array(X, np.float32).reshape(-1, 576)
    for i in (0, 2, 4):
        x = x @ RED[i].T + RED[i + 1]
        if i < 4: x = np.maximum(x, 0)
    x -= x.max(1, keepdims=True); x -= np.log(np.exp(x).sum(1, keepdims=True)); k = x[:, 36] < np.log(.9)
    return np.array(B, float)[k] / 2, (x[:, :36] - np.maximum(x[:, 36:], -8))[k]


def puntaje(cajas, etq, B, S):
    """Matriz recuadro × etiqueta: qué tan claro se ve ese rótulo ahí."""
    Z = np.zeros((len(cajas), len(etq))); h = B[:, 3] - B[:, 1]; cx, cy = (B[:, 0] + B[:, 2]) / 2, (B[:, 1] + B[:, 3]) / 2
    der, izq = np.full(len(B), -1), np.zeros(len(B), bool)                      # signo pegado a la derecha: «290» son tres
    for i in range(len(B)):
        q = np.flatnonzero((B[:, 0] >= B[i, 2] - 1) & (B[:, 0] - B[i, 2] < .5 * h[i]) & (np.abs(cy - cy[i]) < .25 * h[i]) & (np.abs(h - h[i]) < .3 * h[i]))
        if len(q): der[i] = q[np.argmin(B[q, 0])]; izq[der[i]] = True
    for a, c in enumerate(cajas):
        dentro = [i for i in np.flatnonzero((cx > c[0] - 8) & (cx < c[2] + 8) & (cy > c[1] - 8) & (cy < c[3] + 8)) if not izq[i]]
        for e, t in enumerate(etq):
            for i in dentro:
                s, j = 0, i
                for x in t:
                    if j < 0: break
                    s += min(S[j, SIGNOS.index(x)], 6); j = der[j]
                else:
                    if j < 0: Z[a, e] = max(Z[a, e], s / len(t))
    return Z


def reparte(C):
    """Asignación de costo mínimo (algoritmo húngaro) para una matriz cuadrada: la columna de cada fila."""
    n = len(C); u, v, p, por = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i; j0 = 0; mv, us = [1e18] * (n + 1), [False] * (n + 1)
        while True:
            us[j0] = True; d = 1e18
            for j in range(1, n + 1):
                if us[j]: continue
                if (c := C[p[j0] - 1][j - 1] - u[p[j0]] - v[j]) < mv[j]: mv[j], por[j] = c, j0
                if mv[j] < d: d, j1 = mv[j], j
            for j in range(n + 1):
                if us[j]: u[p[j]] += d; v[j] -= d
                else: mv[j] -= d
            j0 = j1
            if not p[j0]: break
        while j0: p[j0] = p[por[j0]]; j0 = por[j0]
    r = [0] * n
    for j in range(1, n + 1): r[p[j] - 1] = j - 1
    return r


def ordena(cajas, etq, B, S):
    """Las cajas en el orden de sus etiquetas: el de lectura, salvo que los rótulos digan otra cosa."""
    Z, mejor = puntaje(cajas, etq, B, S), None
    for a in (0, 1):
        Q = Z.copy()
        for j, c in enumerate(lectura(cajas, a)): Q[cajas.index(c), j] += 1.5
        r = reparte((-Q).tolist()); v = sum(Q[i, j] for i, j in enumerate(r))
        if mejor is None or v > mejor[0] + .01: mejor = v, r
    return [cajas[mejor[1].index(j)] for j in range(len(cajas))]


# --- Propuesta ----------------------------------------------------------------
def lejos(b, c):
    """Distancia de un recorte al pie: el pie suele ir debajo de su figura."""
    dx = max(c[0] - b[2], b[0] - c[2], 0); cx = max(c[0] - (b[0] + b[2]) / 2, (b[0] + b[2]) / 2 - c[2], 0)
    return (max(0, c[1] - b[3]) if (b[1] + b[3]) / 2 < c[1] else 300 + max(0, b[1] - c[3])) + 2 * dx + cx


def figuras(pag, otra=0):
    """Una propuesta por figura de la página. otra: 1, 2… da la siguiente variante distinta de cada figura."""
    pix = pag.get_pixmap(dpi=144, colorspace=pymupdf.csGRAY); g = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width].copy()
    bloques = [b for b in pag.get_text('blocks') if b[6] == 0]; ps = pies(bloques); C = variantes(g, bloques, pag.rect.width, pag.rect.height); rot = None; out = []
    for i, (caja, t) in enumerate(ps or [(None, '')]):
        e = esperados(t); n = max(1, len(e)) if ps else None; G = []
        for k in ORDEN:
            bs = [b for b in C[k] if not ps or min(range(len(ps)), key=lambda j: lejos(b, ps[j][0])) == i]
            if bs and not any(len(bs) == len(x) and all(max(abs(p - q) for p, q in zip(a, b)) < 4 for a, b in zip(sorted(bs), sorted(x))) for x in G): G.append(bs)
        if not G: continue
        if n: G.sort(key=lambda x: abs(len(x) - n))
        bs = lectura(G[otra % len(G)]); cuadra = len(bs) == len(e)
        if cuadra:
            if rot is None: rot = rotulos(g)
            bs = ordena(bs, e, *rot)
        m = re.match(rf'\s*\w+\.?\s*(\d+)(?:\s*(?:{GUION}|[\x00-\x1f\x80-\x9f])\s*(\d+))?', t)
        num = m and (f'{m[1]}–{m[2]}' if m[2] and e and e[0] == m[1] else m[1])
        ks = [str(int(e[0]) + j) for j in range(len(bs))] if e and e[0].isdigit() else e + [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in e]
        out.append({'num': num, 'paneles': [{'k': k, 'caja': [round(v, 1) for v in b]} for k, b in zip(ks, bs)], 'esperados': len(e), 'cuadra': cuadra})
    return out
