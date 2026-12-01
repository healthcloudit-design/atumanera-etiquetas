"""Estampa el logo GOA sobre las fotos de producto (fondo gris, prendas negras).
El logo sigue las luces y arrugas de la tela (sombreado relativo + desplazamiento leve)
para que se vea estampado y no pegado. También genera versiones roja y blanca.

Uso: python3 estampar.py <carpeta-fotos> <logo-black.svg> <salida>
"""
import io, re, sys, os, subprocess
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SRC, LOGO_SVG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

D = re.search(r'\sd="([^"]+)"', open(LOGO_SVG, encoding='utf-8').read()).group(1)
SUBS = re.findall(r'M[^M]+', D)
def _minx(sp): return min(map(float, re.findall(r'-?\d+\.?\d*', sp)[0::2]))
PARTS = {
    'full': (D, (0, 0, 353, 112)),
    'eye':  (''.join(s for s in SUBS if _minx(s) < 237), (4, 4, 236, 108)),
    'goa':  (''.join(s for s in SUBS if _minx(s) >= 237), (238, 41, 350, 95)),
}


def mask(part, width, rot=0):
    """Máscara (0..1) de una parte del logo, de ancho `width` px, rotada `rot` grados (antihorario)."""
    d, (x0, y0, x1, y1) = PARTS[part]
    w, h = x1 - x0, y1 - y0
    W = int(round(width)); H = int(round(width * h / w))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{W*2}" height="{H*2}">'
           f'<path fill="#fff" fill-rule="evenodd" d="{d}"/></svg>')
    png = subprocess.run(['rsvg-convert'], input=svg.encode(), capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).getchannel('A').resize((W, H), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return np.asarray(im).astype(float) / 255


def place(canvas, m, cx, cy):
    h, w = m.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    canvas[y0:y0 + h, x0:x0 + w] = np.maximum(canvas[y0:y0 + h, x0:x0 + w], m)


def garment_mask(lum, bg):
    m = (lum < bg - 45).astype(float)
    m = ndi.binary_closing(m > 0, iterations=3)
    m = ndi.binary_fill_holes(m)
    return ndi.gaussian_filter(m.astype(float), 1.2)


def shading(lum, gm):
    """Sombreado relativo de la tela: luz local / luz media de la prenda (≈1 en zonas planas)."""
    l = ndi.gaussian_filter(lum, 1.5)
    base = ndi.gaussian_filter(lum * gm, 45) / np.maximum(ndi.gaussian_filter(gm, 45), 1e-3)
    return np.clip(l / np.maximum(base, 1), 0.35, 1.9)


def recolor(img, gm, rgb, strength):
    """Tiñe la prenda negra a `rgb` conservando sus luces: color = rgb * sombreado^strength."""
    a = np.asarray(img).astype(float)
    lum = a.mean(axis=2)
    s = shading(lum, gm) ** strength
    detail = (lum - ndi.gaussian_filter(lum, 1.2)) * 1.4          # textura fina del tejido
    col = np.clip(np.array(rgb)[None, None, :] * s[..., None] + detail[..., None], 0, 255)
    out = a * (1 - gm[..., None]) + col * gm[..., None]
    return Image.fromarray(out.astype(np.uint8))


def stamp(img, logo_m, ink, gm, ink_alpha=.96, disp=2.5):
    """Estampa la máscara `logo_m` en color `ink` siguiendo la tela."""
    a = np.asarray(img).astype(float)
    lum = a.mean(axis=2)
    s = shading(lum, gm)
    # desplazamiento leve según la pendiente de la luz (el estampado "sube y baja" con las arrugas)
    gy, gx = np.gradient(ndi.gaussian_filter(lum, 6))
    yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]].astype(float)
    k = disp / max(np.abs(gx).max(), np.abs(gy).max(), 1e-3) * 4
    m = ndi.map_coordinates(logo_m, [yy - gy * k, xx - gx * k], order=1)
    m = ndi.gaussian_filter(m, .55) * ink_alpha * gm
    ink = np.array(ink, float)
    lightness = ink.mean() / 255
    # tinta clara: toma más sombra de la tela; tinta oscura: casi no cambia
    ss = s ** (0.85 if lightness > .5 else 0.25)
    detail = (lum - ndi.gaussian_filter(lum, 1.2)) * (1.6 if lightness > .5 else .6)
    col = np.clip(ink[None, None, :] * ss[..., None] + detail[..., None], 0, 255)
    out = a * (1 - m[..., None]) + col * m[..., None]
    return Image.fromarray(out.astype(np.uint8))


def load(name):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    lum = np.asarray(im).astype(float).mean(axis=2)
    bg = np.median(np.concatenate([lum[:20].ravel(), lum[-20:].ravel()]))
    return im, garment_mask(lum, bg)


WHITE, BLACK, RED = (240, 240, 238), (22, 22, 24), (200, 32, 42)
COLORS = {  # nombre → (color de prenda o None si queda negra, tinta del logo, tinta del detalle)
    'negra': (None, WHITE, RED),
    'roja':  ((196, 30, 40), WHITE, WHITE),
    'blanca': ((236, 236, 232), BLACK, RED),
}


def logo_layer(shape, items):
    canvas = np.zeros(shape)
    for part, width, cx, cy, rot in items:
        place(canvas, mask(part, width, rot), cx, cy)
    return canvas


def stack(cx, top, w, goa_ratio=.62, gap=.10):
    eh = w * 104 / 232
    gw = w * goa_ratio
    gh = gw * 54 / 112
    return [('eye', w, cx, top + eh / 2, 0), ('goa', gw, cx, top + eh + w * gap + gh / 2, 0)]


# Ubicaciones (px sobre la foto de 1024×1024). Medidas sobre las fotos reales.
JOBS = {
    # slug: (foto, [capas logo], [capas detalle], recolor permitido)
    'remera':        ('remera-frente.jpg',     stack(512, 290, 300), [('goa', 46, 640, 205, 90)], True),
    'buzo':          ('buzo-frente.jpg',       stack(512, 442, 250), [], True),
    'bermuda':       ('bermuda-frente.jpg',    [('goa', 330, 330, 660, 92), ('eye', 150, 690, 470, -4)], [], True),
    'calza-corta':   ('calza-corta-frente.jpg', [('goa', 250, 335, 640, 92), ('eye', 84, 512, 222, 0)], [], False),
    'calza-larga':   ('calza-larga-frente.jpg', [('goa', 300, 412, 470, 92), ('eye', 80, 512, 150, 0)], [], False),
    'guantes-box':   ('guantes-box.jpg',       [('full', 235, 392, 335, 0), ('goa', 130, 400, 712, 0), ('goa', 115, 692, 712, 0)], [], False),
    'guantes-mma':   ('guantes-mma.jpg',       [('full', 215, 290, 455, 0), ('full', 215, 712, 455, 0), ('goa', 120, 296, 700, 0), ('goa', 120, 712, 700, 0)], [], False),
    'tibiales':      ('tibiales.jpg',          [('goa', 230, 382, 420, 90), ('goa', 230, 646, 420, 90)], [], False),
    'vendas':        ('vendas.jpg',            [('full', 185, 585, 578, 16)], [], False),
    'bucal':         ('bucales.jpg',           [('full', 210, 790, 560, 0)], [], False),
}


def run(only=None):
    for slug, (photo, items, details, can_recolor) in JOBS.items():
        if only and slug not in only:
            continue
        base, gm = load(photo)
        shape = gm.shape
        lm = logo_layer(shape, items)
        dm = logo_layer(shape, details) if details else None
        variants = COLORS.items() if can_recolor else [('negra', COLORS['negra'])]
        for cname, (garment_rgb, ink, dink) in variants:
            im = base if garment_rgb is None else recolor(base, gm, garment_rgb, .85 if sum(garment_rgb) > 600 else 1.0)
            im = stamp(im, lm, ink, gm)
            if dm is not None:
                im = stamp(im, dm, dink, gm)
            name = slug if not can_recolor else f'{slug}-{cname}'
            im.save(os.path.join(OUT, name + '.jpg'), quality=88, optimize=True)
            print('ok', name)


if __name__ == '__main__':
    run(sys.argv[4:] or None)
