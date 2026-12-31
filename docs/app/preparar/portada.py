"""Título y cita corta de un artículo, leídos de su PDF. No consulta nada por internet. Prueba: python prueba_portada.py"""
import re, unicodedata, pymupdf
from collections import Counter

RUIDO = re.compile(r'untitled|sin t[ií]tulo|microsoft|\.(docx?|indd|tiff?|pdf|qxd|p65)\b|car[aá]tula|digitalcommons|@|https?:|^\W*(revista|bolet[ií]n|museu|museo|universi|ciencia unisalle)|journal of|autoridad|-$|\b(de|del|los|las|y|the|of|and|for|para|da|do|dos)$', re.I)
SITIO = re.compile(r'universi|museu|institu|depart|program|facult|laborat|cent(er|re|ro)\b|research|college|school|nacional|national|abstract|resum|key|clave|colombia|brasil|usa\b|entomolog|biolog|cienc|scienc|coleoptera|received|accepted|inae\b|inas\b|idae\b|article|volum', re.I)
NOMBRE = re.compile(r"(?:(?:(?:de|da|do|dos|del|la|van|von|di) )*[A-ZÀ-Þ][^\W\d_'’.-]*(?:['’.-]+[^\W\d_]*)* ?){2,7}")
MARCAS = re.compile(r'[\d*†‡§¶¹²³⁴⁵⁶⁷⁸⁹⁰]+')
ANIO = r'((?:19|20(?=[0-4]))\d\d)(?!\d)'


def llano(t): return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()).lower()


def apellido(n):
    """«Brett C. Ratcliffe», «Ratcliffe, B.C.» y «Ratcliffe BC» → Ratcliffe, con su partícula si la lleva."""
    n = re.sub(r'(?:\s+(?:[A-ZÀ-Þ]\.?-?){1,4})+$', '', n.split(',')[0].strip(' .'))
    m = re.search(r"(?:^|\s)((?:(?:de|da|do|dos|del|la|van|von|di)\s+)*[^\W\d_][\w'’-]+)$", re.sub(r'\s+', ' ', n), re.I)
    return re.sub(r"[^\W\d_]+", lambda p: p[0].lower() if p[0].lower() in ('de', 'da', 'do', 'dos', 'del', 'la', 'van', 'von', 'di') else p[0].capitalize() if p[0].isupper() else p[0], m[1]) if m else ''


def nombres(t):
    """Autores de un renglón de firmas; [] si algo no parece un nombre."""
    ps = [re.sub(r'\s+', ' ', p).strip(' .') for p in re.split(r'[,;&·•|]|\s(?:and|y|e)\s', MARCAS.sub(' , ', re.sub(r'\([^)]*\)|\S+@\S+', ' ', f' {t} ')))]
    ps = [p for p in ps if len(p) > 1]
    return ps if ps and not SITIO.search(t) and all(NOMBRE.fullmatch(p) and re.search(r'[^\W\d_]{3}', p) for p in ps) else []


def firma(ns, anio):
    ns = [a for a in map(apellido, ns) if len(a) > 2]
    return f'{ns[0] if len(ns) == 1 else " & ".join(ns) if len(ns) == 2 else ns[0] + " et al."} {anio}' if ns and anio else ''


def renglones(pag):
    ls = []
    for b in pag.get_text('dict', flags=pymupdf.TEXTFLAGS_TEXT)['blocks']:
        for l in b['lines']:
            ss = [(s['text'].replace('_', ' ').replace('\u00ad', '-'), bool(s['flags'] & 2 or re.search('Ital|Obli', s['font'])), s['flags'] & 1) for s in l['spans']]
            if any(s[0].strip() for s in ss) and l['dir'][0] > .9: ls.append((max(l['spans'], key=lambda s: len(s['text'].strip()))['size'], ss, l['bbox']))
    return ls


def marcado(ls):
    """Texto seguido, con lo que va en cursiva entre _guiones bajos_."""
    t = ''.join(f'⟦{s}⟧' if i and s.strip() else s for _, ss, _ in ls for s, i, _ in [*ss, (' ', False, 0)])
    return re.sub(r'⟦(\s*)(.*?)(\s*)⟧', r'\1_\2_\3', re.sub(r'⟧(\s*)⟦', r'\1', re.sub(r'\s+', ' ', t))).strip(' *')


def portada(doc, n=0):
    """(título, cita corta) según la primera página y los metadatos del PDF. Lo que no es claro queda vacío."""
    pag = doc[n].get_text()
    if n < 2 and n + 1 < len(doc) and re.search(r'CITATIONS?\s|ResearchGate|DigitalCommons|JSTOR|Item Type', pag): return portada(doc, n + 1)
    ls, grupos = renglones(doc[n]), []                                           # grupos: renglones seguidos con el mismo tamaño de letra
    for i, (z, _, c) in enumerate(ls):
        if grupos and abs(ls[grupos[-1][-1]][0] - z) <= .6 and -z < c[1] - ls[grupos[-1][-1]][2][3] < 1.6 * z: grupos[-1].append(i)
        else: grupos.append([i])
    meta, xml = re.sub(r'\s+', ' ', (doc.metadata.get('title') or '')).strip('\ufeff '), doc.get_xml_metadata() or ''
    sirve = lambda t: not t[:1].islower() and len(t.split()) >= 4 and 24 < len(llano(t)) < 350 and not RUIDO.search(t) and not nombres(t)
    cand = [(ls[g[0]][0], g, t) for g in grupos if sirve(t := marcado(ls[i] for i in g))]
    peso = Counter()
    for z, ss, _ in ls: peso[round(z)] += sum(len(s[0]) for s in ss)
    m, normal = llano(meta), peso.most_common(1)[0][0] if peso else 0
    z, g, titulo = next((c for c in cand if len(m) > 14 and llano(c[2]).startswith(m[:60])), None) or max((c for c in cand if c[0] > normal + 1), key=lambda c: c[0], default=(0, None, ''))
    if not g and sirve(meta) and m[:40] in llano(pag): titulo = meta
    if not titulo: return '', ''
    # una referencia al propio artículo («Autores (año) Título») es lo más seguro
    plano = re.sub(r'\s+', ' ', pag + (doc[n + 1].get_text() if n + 1 < len(doc) else ''))
    for r in re.finditer(ANIO + r'[a-z]?[).:,]*\s', plano):
        if llano(plano[r.end():r.end() + 80])[:22] == llano(titulo)[:22]:
            antes = re.split(r'(?:citation|cite this[^:]*|cite as|citar[^:]*|citaci[oó]n|cita|citado como)\s*:?\s', plano[max(0, r.start() - 250):r.start()], flags=re.I)
            if len(antes) > 1:
                a = re.sub(r'(?<=[\s-])(?:[A-ZÀ-Þ]{1,3}\.?[ -]?)+(?=[,;&(.\s]|$)', ' ', antes[-1]); ps = [p.strip(' .(') for p in re.split(r'[,;&(]|\s(?:and|y|e)\s', a)]
                if c := firma([p for p in ps if len(p) > 2], r[1]): return titulo, c
    autores = []
    for _, ss, _ in ls[g[-1] + 1:g[-1] + 12] if g else []:
        t = ''.join(s for s, _, sup in ss if not sup)
        if not MARCAS.sub('', t).strip(' ,;&') : continue
        if ns := [] if re.match(r'\s*[\d¹]', t) else nombres(t): autores += ns
        elif autores: break
    if not autores:
        x = re.search(r'<dc:creator>(.*?)</dc:creator>', xml, re.S); x = [re.sub(r'<[^>]+>', '', y).strip() for y in re.findall(r'<rdf:li[^>]*>(.*?)</rdf:li>', x[1], re.S)] if x else []
        autores = x if len(x) > 1 and all(llano(apellido(y)) in llano(pag) for y in x) else []
    # si después del último nombre leído sigue otro, la lista está incompleta: mejor vacía
    if autores and (u := apellido(autores[-1])) and any(not SITIO.search(x[1]) for x in re.finditer(re.escape(u) + r'[\d\s,*†‡§¹²³]*(?:[,;&]|\s(?:and|y|e)\s)[\s\d¹²³*]*([A-ZÀ-Þ][^\W\d_.]*\.?\s[^,;&\n]{3,40})', pag[:3000], re.I)): autores = []
    if len(autores) == 1: autores = []                                           # un solo nombre suele ser una lista leída a medias
    anio = next((x[1] for r in (r'(?:©|\(c\)|copyright)\D{0,40}' + ANIO, r'\d\s*(?:\(\d+(?:[-–]\d+)?\))?\s*:\s*e?[\d–-]+\s*[,.]?\s*\(?' + ANIO, ANIO + r'\s+·', r'\(' + ANIO + r'\)\s*\d+',
                 r'(?:published|publicad[oa]|publication date|date of issue)\D{0,30}(?:\d{1,2}\D{1,14})?' + ANIO, r'accepted\D{0,20}(?:\d{1,2}\D{1,14})?' + ANIO) if (x := re.search(r, pag, re.I))), '')
    hecho = (doc.metadata.get('creationDate') or '')[2:6]
    return titulo, firma(autores, anio or (hecho if hecho and hecho in pag else ''))
