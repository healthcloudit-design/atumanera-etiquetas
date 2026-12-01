"""Genera mockups SVG (y JPG) de la tienda GOA: prendas y equipamiento con el logo.
Uso: python3 gen.py <logo-black.svg> <outdir>
"""
import re, sys, os, subprocess

LOGO_SRC = open(sys.argv[1], encoding='utf-8').read()
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LOGO_D = re.search(r'\sd="([^"]+)"', LOGO_SRC).group(1)
LOGO_W, LOGO_H = 353, 112
# El logo es un solo path: se separa en el ojo (con el punto) y la palabra "goa",
# para armar la versión apilada que usan en el dojo (ojo arriba, "goa" abajo).
_subs = re.findall(r'M[^M]+', LOGO_D)
def _bbox(sp):
    n = list(map(float, re.findall(r'-?\d+\.?\d*', sp)))
    return min(n[0::2]), max(n[0::2]), min(n[1::2]), max(n[1::2])
EYE_D = ''.join(sp for sp in _subs if _bbox(sp)[0] < 237)
GOA_D = ''.join(sp for sp in _subs if _bbox(sp)[0] >= 237)
EYE_BB = (4, 4, 236, 108)     # x0, y0, x1, y1 en unidades del logo
GOA_BB = (238, 41, 350, 95)

COL = {
    'negro':  dict(base='#1a1a1c', hi='#3a3a3e', lo='#08080a', seam='#000000', logo='#ffffff', acc='#D7262E'),
    'blanco': dict(base='#f4f4f2', hi='#ffffff', lo='#c9c9c6', seam='#a9a9a6', logo='#111111', acc='#D7262E'),
    'rojo':   dict(base='#c8202a', hi='#e5434b', lo='#7d0f15', seam='#5e0a0f', logo='#ffffff', acc='#111111'),
}
RED = '#D7262E'


def logo(x, y, w, color, rot=0, opacity=1):
    """Logo GOA con su esquina sup-izq en (x,y) y ancho w."""
    s = w / LOGO_W
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s:.4f})" opacity="{opacity}">'
            f'<path fill="{color}" fill-rule="evenodd" d="{LOGO_D}"/></g>')


def logo_c(cx, cy, w, color, rot=0, opacity=1, flip=False):
    h = w * LOGO_H / LOGO_W
    fl = ' scale(-1,1)' if flip else ''
    return (f'<g transform="translate({cx},{cy}){fl} rotate({rot}) translate({-w/2},{-h/2}) scale({w/LOGO_W:.4f})" opacity="{opacity}">'
            f'<path fill="{color}" fill-rule="evenodd" d="{LOGO_D}"/></g>')


def part(d, bb, cx, cy, w, color, rot=0, opacity=1, flip=False):
    """Dibuja una parte del logo (ojo o 'goa') centrada en (cx,cy) con ancho w."""
    x0, y0, x1, y1 = bb
    sc = w / (x1 - x0)
    fl = ' scale(-1,1)' if flip else ''
    return (f'<g transform="translate({cx},{cy}){fl} rotate({rot}) scale({sc:.4f}) translate({-(x0+x1)/2},{-(y0+y1)/2})" opacity="{opacity}">'
            f'<path fill="{color}" fill-rule="evenodd" d="{d}"/></g>')


def logo_stack(cx, top, w, color, goa_ratio=.62, gap=.10):
    """Versión apilada (como las remeras del dojo): ojo arriba, 'goa' grande abajo."""
    eh = w * (EYE_BB[3] - EYE_BB[1]) / (EYE_BB[2] - EYE_BB[0])
    gw = w * goa_ratio
    gh = gw * (GOA_BB[3] - GOA_BB[1]) / (GOA_BB[2] - GOA_BB[0])
    return (part(EYE_D, EYE_BB, cx, top + eh / 2, w, color) +
            part(GOA_D, GOA_BB, cx, top + eh + w * gap + gh / 2, gw, color))


def red_tag(x, y, h, color=RED):
    """Detalle rojo chico cerca del cuello (en el dojo llevan una marca roja vertical)."""
    w = h * (GOA_BB[2] - GOA_BB[0]) / (GOA_BB[3] - GOA_BB[1])
    return part(GOA_D, GOA_BB, x, y, w, color, rot=90)


def defs(c, uid):
    return f'''<defs>
  <radialGradient id="bg" cx="50%" cy="42%" r="75%">
    <stop offset="0" stop-color="#f3f3f4"/><stop offset="1" stop-color="#d6d7da"/></radialGradient>
  <linearGradient id="sh{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c['hi']}"/><stop offset=".45" stop-color="{c['base']}"/><stop offset="1" stop-color="{c['lo']}"/></linearGradient>
  <linearGradient id="vs{uid}" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000" stop-opacity=".28"/><stop offset=".18" stop-color="#000" stop-opacity="0"/>
    <stop offset=".82" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>
  <radialGradient id="floor"><stop offset="0" stop-color="#000" stop-opacity=".28"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="6"/></filter>
</defs>'''


def frame(body, c, uid, floor=(500, 905, 330, 34), tag=None):
    fx, fy, rx, ry = floor
    t = ''
    if tag:
        t = (f'<g><rect x="40" y="40" width="{24 + 13*len(tag)}" height="40" rx="20" fill="#111"/>'
             f'<text x="{52 + 6.5*len(tag)}" y="67" font-family="DejaVu Sans, Arial" font-weight="700" font-size="18" '
             f'letter-spacing="1.5" fill="#fff" text-anchor="middle">{tag}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">
{defs(c, uid)}
<rect width="1000" height="1000" fill="url(#bg)"/>
<ellipse cx="{fx}" cy="{fy}" rx="{rx}" ry="{ry}" fill="url(#floor)"/>
{body}
{t}
</svg>'''


def fill(path, uid, c, extra=''):
    """Prenda: color base + volumen + sombra lateral + contorno."""
    return (f'<path d="{path}" fill="url(#sh{uid})"/>'
            f'<path d="{path}" fill="url(#vs{uid})"/>'
            f'<path d="{path}" fill="none" stroke="{c["seam"]}" stroke-opacity=".55" stroke-width="2.5" {extra}/>')


def seam(d, c, w=2, op=.5, dash='7 6'):
    return f'<path d="{d}" fill="none" stroke="{c["seam"]}" stroke-width="{w}" stroke-opacity="{op}" stroke-dasharray="{dash}"/>'


def fold(d, op=.18, w=14):
    return f'<path d="{d}" fill="none" stroke="#000" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round" filter="url(#soft)"/>'


def hl(d, op=.16, w=14):
    return f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round" filter="url(#soft)"/>'


# ── Prendas ──────────────────────────────────────────────────────────────────
def tee(c, uid):
    S, X, Y = 10.6, 500, 120
    pts = '''M-9.6,0.4 Q0,11.25 9.6,0.4 L23.5,4.2 Q25.2,4.8 26.6,6.6 L39.6,18 Q40.2,18.8 39.6,19.6
      L30,31.2 Q29.2,31.6 28.6,30.7 Q27.4,28 27,25.6 Q26.3,50 27.7,72.6 Q27.6,73.6 26.6,73.7
      Q0,74.9 -26.6,73.7 Q-27.6,73.6 -27.7,72.6 Q-26.3,50 -27,25.6 Q-27.4,28 -28.6,30.7
      Q-29.2,31.6 -30,31.2 L-39.6,19.6 Q-40.2,18.8 -39.6,18 L-26.6,6.6 Q-25.2,4.8 -23.5,4.2 Z'''
    def tr(m):
        x, y = float(m.group(1)), float(m.group(2))
        return f'{X + x*S:.1f},{Y + y*S:.1f}'
    d = re.sub(r'(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)', tr, ' '.join(pts.split()))
    P = lambda x, y: f'{X + x*S:.1f},{Y + y*S:.1f}'
    neck = f'M{P(-9.6,0.4)} Q{P(0,11.25)} {P(9.6,0.4)} Q{P(0,7.8)} {P(-9.6,0.4)} Z'
    body = fill(d, uid, c)
    body += f'<path d="{neck}" fill="{c["lo"]}" opacity=".85"/>'
    body += seam(f'M{P(-8.6,2.2)} Q{P(0,10.2)} {P(8.6,2.2)}', c, op=.45)
    body += seam(f'M{P(26.6,6.6)} Q{P(25.6,16)} {P(27,25.6)}', c, op=.35)
    body += seam(f'M{P(-26.6,6.6)} Q{P(-25.6,16)} {P(-27,25.6)}', c, op=.35)
    body += seam(f'M{P(-26.9,71.2)} Q{P(0,72.4)} {P(26.9,71.2)}', c, op=.4)
    body += fold(f'M{P(-14,40)} Q{P(-16,55)} {P(-12,68)}', .14) + fold(f'M{P(15,44)} Q{P(13,58)} {P(17,69)}', .12)
    body += hl(f'M{P(-6,22)} Q{P(-2,40)} {P(-5,62)}', .10, 30)
    body += logo_stack(X, Y + 13*S, 27*S, c['logo'])
    tagc = '#ffffff' if c is COL['rojo'] else RED
    body += red_tag(X + 13*S, Y + 7.6*S, 1.7*S, tagc)
    return frame(body, c, uid)


def hoodie(c, uid):
    body_p = ('M330,215 Q285,228 262,262 L178,560 Q170,592 180,640 L196,742 Q200,762 222,760 L262,756 '
              'Q282,754 280,732 L268,520 L300,430 L300,800 Q300,826 326,828 L674,828 Q700,826 700,800 '
              'L700,430 L732,520 L720,732 Q718,754 738,756 L778,760 Q800,762 804,742 L820,640 '
              'Q830,592 822,560 L738,262 Q715,228 670,215 Q610,196 500,196 Q390,196 330,215 Z')
    hood = ('M372,214 Q372,110 500,104 Q628,110 628,214 Q600,300 500,312 Q400,300 372,214 Z')
    hood_in = 'M412,222 Q420,150 500,146 Q580,150 588,222 Q560,282 500,290 Q440,282 412,222 Z'
    pocket = 'M370,622 L630,622 L672,742 L328,742 Z'
    s = fill(body_p, uid, c)
    s += fill(hood, uid, c)
    s += f'<path d="{hood_in}" fill="{c["lo"]}" opacity=".9"/>'
    s += f'<path d="{hood_in}" fill="#000" opacity=".25"/>'
    # cordones
    for x in (470, 530):
        s += f'<path d="M{x},296 Q{x - 4},360 {x + (4 if x > 500 else -4)},420" fill="none" stroke="{c["hi"]}" stroke-width="7" stroke-linecap="round"/>'
        s += f'<rect x="{x-6}" y="414" width="12" height="20" rx="4" fill="{c["seam"]}"/>'
    s += f'<path d="{pocket}" fill="{c["base"]}" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
    s += f'<path d="{pocket}" fill="url(#vs{uid})" opacity=".6"/>'
    s += seam('M380,632 L620,632 L656,736', c, op=.4) + seam('M344,736 L380,632', c, op=.4)
    s += f'<rect x="300" y="790" width="400" height="38" rx="6" fill="#000" opacity=".18"/>'
    s += seam('M300,790 L700,790', c, op=.5, dash='0')
    for x0, x1 in ((180, 280), (720, 820)):
        s += f'<path d="M{x0+16},712 L{x1-2},708" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
    s += fold('M246,420 Q228,520 218,640', .2) + fold('M754,420 Q772,520 782,640', .2)
    s += fold('M360,470 Q350,540 362,600', .12) + hl('M560,450 Q575,520 566,600', .10, 26)
    s += logo_stack(500, 438, 240, c['logo'])
    return frame(s, c, uid, floor=(500, 900, 360, 36))


def bermuda(c, uid):
    # Fight shorts: cintura ancha con velcro, piernas anchas, tajo lateral en V
    p = ('M262,232 L738,232 L752,300 L808,690 Q812,712 790,716 L560,738 Q540,740 534,720 '
         'L500,520 L466,720 Q460,740 440,738 L210,716 Q188,712 192,690 L248,300 Z')
    s = fill(p, uid, c)
    # cintura
    s += f'<path d="M262,232 L738,232 L750,300 L250,300 Z" fill="{c["lo"]}" opacity=".55"/>'
    s += seam('M256,292 L744,292', c, op=.5) + seam('M266,240 L734,240', c, op=.5)
    # velcro / cordón
    s += f'<rect x="452" y="248" width="96" height="36" rx="6" fill="{c["seam"]}" opacity=".55"/>'
    s += f'<path d="M488,284 Q480,330 470,358 M512,284 Q520,330 530,358" stroke="{c["hi"]}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    # tajos laterales (franja de acento)
    s += f'<path d="M192,690 L238,560 L262,712 Z" fill="{c["acc"]}"/>'
    s += f'<path d="M808,690 L762,560 L738,712 Z" fill="{c["acc"]}"/>'
    # entrepierna y costuras
    s += seam('M500,300 L500,520', c, op=.45)
    s += seam('M214,700 L440,722', c, op=.4) + seam('M560,722 L786,700', c, op=.4)
    s += fold('M380,360 Q360,500 372,660', .16) + fold('M630,360 Q650,500 636,660', .14)
    s += hl('M330,330 Q318,450 330,600', .12, 26)
    # logo en la pierna izquierda (del que mira) y "GOA" en la cintura trasera
    s += part(GOA_D, GOA_BB, 345, 520, 300, c['logo'], rot=-86)
    s += part(EYE_D, EYE_BB, 642, 420, 150, c['logo'], rot=4)
    return frame(s, c, uid, floor=(500, 800, 320, 30))


def calza(c, uid, larga):
    bottom = 880 if larga else 560
    knee = 610 if larga else 520
    if larga:
        p = (f'M300,190 L700,190 L716,280 L668,{knee} L632,{bottom} Q630,898 612,898 L548,898 Q532,898 530,880 '
             f'L512,420 L500,380 L488,420 L470,880 Q468,898 452,898 L388,898 Q370,898 368,{bottom} '
             f'L332,{knee} L284,280 Z')
    else:
        p = ('M300,250 L700,250 L716,330 L708,600 Q706,620 686,622 L540,628 Q522,628 520,610 '
             'L500,460 L480,610 Q478,628 460,628 L314,622 Q294,620 292,600 L284,330 Z')
    s = fill(p, uid, c)
    top = 190 if larga else 250
    s += f'<path d="M300,{top} L700,{top} L708,{top+52} L292,{top+52} Z" fill="#000" opacity=".22"/>'
    s += seam(f'M296,{top+52} L704,{top+52}', c, op=.5)
    # franjas laterales de acento
    if larga:
        s += f'<path d="M284,280 L332,{knee} L368,{bottom} L384,{bottom} L350,{knee} L302,280 Z" fill="{c["acc"]}" opacity=".95"/>'
        s += f'<path d="M716,280 L668,{knee} L632,{bottom} L616,{bottom} L650,{knee} L698,280 Z" fill="{c["acc"]}" opacity=".95"/>'
        s += f'<path d="M368,868 L466,872" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
        s += f'<path d="M534,872 L632,868" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
        s += fold('M420,430 Q410,640 424,860', .16) + fold('M580,430 Q590,640 576,860', .14)
        s += hl('M380,320 Q372,500 392,700', .14, 22)
        s += part(GOA_D, GOA_BB, 410, 560, 260, c['logo'], rot=-85)
        s += part(EYE_D, EYE_BB, 500, 216, 90, c['logo'])
    else:
        s += f'<path d="M284,330 L292,600 L310,602 L302,330 Z" fill="{c["acc"]}"/>'
        s += f'<path d="M716,330 L708,600 L690,602 L698,330 Z" fill="{c["acc"]}"/>'
        s += seam('M296,600 L478,606', c, op=.4) + seam('M522,606 L704,600', c, op=.4)
        s += fold('M410,380 Q400,500 414,600', .15) + hl('M360,360 Q352,470 366,580', .12, 22)
        s += part(GOA_D, GOA_BB, 392, 470, 200, c['logo'], rot=-88)
        s += part(EYE_D, EYE_BB, 500, 276, 90, c['logo'])
    return frame(s, c, uid, floor=(500, 920 if larga else 700, 260 if larga else 300, 26))


# ── Equipamiento ─────────────────────────────────────────────────────────────
def guante_box(c, uid, cx=500, cy=470, sc=1.0, mirror=False):
    g = (f'<g transform="translate({cx},{cy}) scale({-sc if mirror else sc},{sc}) translate(-500,-470)">')
    main = ('M360,250 Q360,150 470,140 Q610,130 660,220 Q700,300 690,420 Q684,500 640,540 '
            'L640,620 L380,620 L380,560 Q330,520 330,420 Q330,330 360,250 Z')
    thumb = 'M352,330 Q290,330 282,400 Q276,470 336,500 Q372,516 390,470 Q402,420 380,360 Z'
    cuff = 'M372,600 L648,600 Q660,604 660,618 L660,790 Q660,806 644,806 L376,806 Q360,806 360,790 L360,618 Q360,604 372,600 Z'
    s = g + fill(main, uid, c) + fill(thumb, uid, c)
    s += fold('M360,340 Q392,420 384,500', .25, 10)
    s += hl('M430,200 Q520,170 610,230', .22, 26) + hl('M600,300 Q640,380 620,480', .12, 22)
    s += seam('M372,560 Q500,590 648,540', c, op=.45)
    s += fill(cuff, uid, c)
    s += f'<rect x="360" y="660" width="300" height="86" fill="{c["acc"]}"/>'
    s += f'<rect x="360" y="660" width="300" height="86" fill="url(#vs{uid})"/>'
    s += seam('M364,668 L656,668', COL['negro'], op=.35) + seam('M364,738 L656,738', COL['negro'], op=.35)
    s += logo_c(512, 400, 230, c['logo'], rot=-6, flip=mirror)
    s += '</g>'
    return s


def guantes_box(c, uid):
    s = guante_box(c, uid + 'b', cx=600, cy=470, sc=.82, mirror=True)
    s += guante_box(c, uid, cx=410, cy=500, sc=.86)
    return frame(s, c, uid, floor=(505, 880, 360, 34)).replace(
        defs(c, uid), defs(c, uid) + defs(c, uid + 'b').replace('<radialGradient id="bg"', '<radialGradient id="bgx"'), 1)


def guantes_mma(c, uid):
    def one(cx, cy, sc, mirror):
        s = f'<g transform="translate({cx},{cy}) scale({-sc if mirror else sc},{sc}) translate(-500,-480)">'
        pad = ('M350,300 Q350,230 430,220 L600,214 Q670,214 680,280 L690,430 Q692,470 660,488 '
               'L640,500 L380,500 Q350,480 346,440 Z')
        s += f'<path d="M380,500 L640,500 L644,700 L376,700 Z" fill="{c["lo"]}"/>'
        # dedos libres (asoman)
        for i, x in enumerate((392, 452, 512, 572)):
            s += (f'<rect x="{x}" y="160" width="52" height="{90 - abs(i-1.5)*10}" rx="26" fill="#d7a989"/>'
                  f'<rect x="{x}" y="160" width="52" height="{90 - abs(i-1.5)*10}" rx="26" fill="url(#vs{uid})"/>')
        s += fill(pad, uid, c)
        s += f'<path d="M346,330 Q300,350 300,410 Q302,460 350,470 Z" fill="#d7a989"/>'
        for x in (430, 490, 550, 610):
            s += f'<path d="M{x},224 L{x+4},296" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
        s += hl('M420,250 Q520,236 640,260', .2, 20)
        s += seam('M356,300 Q510,316 680,298', c, op=.4)
        s += f'<rect x="368" y="560" width="288" height="96" rx="12" fill="{c["acc"]}"/>'
        s += f'<rect x="368" y="560" width="288" height="96" rx="12" fill="url(#vs{uid})"/>'
        s += logo_c(516, 400, 220, c['logo'], rot=-2, flip=mirror)
        s += '</g>'
        return s
    s = one(610, 470, .8, True) + one(410, 500, .86, False)
    return frame(s, c, uid, floor=(505, 860, 340, 32))


def tibiales(c, uid):
    def one(cx, cy, sc, mirror):
        s = f'<g transform="translate({cx},{cy}) scale({-sc if mirror else sc},{sc}) translate(-500,-500)">'
        shin = 'M400,140 Q500,110 600,140 Q620,330 610,560 Q600,610 560,624 L440,624 Q400,610 390,560 Q380,330 400,140 Z'
        instep = 'M440,610 L560,610 Q640,640 676,720 Q690,770 650,786 L420,792 Q370,790 380,740 Q392,660 440,610 Z'
        s += fill(shin, uid, c) + fill(instep, uid, c)
        s += f'<path d="M400,140 Q500,110 600,140 L604,190 Q500,164 396,190 Z" fill="#000" opacity=".25"/>'
        s += seam('M412,200 Q500,178 590,200 L596,560 Q500,590 404,560 Z', c, op=.45)
        for y in (250, 420):
            s += f'<rect x="372" y="{y}" width="256" height="40" rx="8" fill="{c["acc"]}"/>'
            s += f'<rect x="372" y="{y}" width="256" height="40" rx="8" fill="url(#vs{uid})"/>'
        s += hl('M470,170 Q456,380 470,580', .2, 26)
        s += logo_c(500, 352, 170, c['logo'], rot=-90, flip=mirror)
        s += logo_c(540, 712, 120, c['logo'], rot=-8, flip=mirror)
        s += '</g>'
        return s
    s = one(610, 470, .78, True) + one(410, 500, .82, False)
    return frame(s, c, uid, floor=(505, 880, 330, 32))


def vendas(c, uid):
    s = ''
    for cx, cy, r, col in ((610, 560, 165, COL['rojo']), (390, 600, 175, c)):
        k = 'v' + str(cx)
        s = s.replace('', '')
        # lateral del rollo (cilindro)
        s += f'<ellipse cx="{cx}" cy="{cy + 70}" rx="{r}" ry="{r*.42}" fill="{col["lo"]}"/>'
        s += f'<rect x="{cx - r}" y="{cy}" width="{2*r}" height="70" fill="{col["base"]}"/>'
        s += f'<rect x="{cx - r}" y="{cy}" width="{2*r}" height="70" fill="url(#vs{uid})"/>'
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r*.42}" fill="{col["hi"]}"/>'
        for i in range(1, 9):
            rr = r - i * r / 10
            s += f'<ellipse cx="{cx}" cy="{cy}" rx="{rr:.1f}" ry="{rr*.42:.1f}" fill="none" stroke="{col["seam"]}" stroke-opacity=".28" stroke-width="2"/>'
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="{r*.16}" ry="{r*.16*.42}" fill="{col["lo"]}"/>'
    # cola desenrollada con el logo
    tail = 'M360,664 Q330,760 420,800 L880,830 Q910,832 912,804 L916,750 Q918,724 890,722 L470,700 Q420,700 400,660 Z'
    s += f'<path d="{tail}" fill="{c["base"]}" stroke="{c["seam"]}" stroke-opacity=".5" stroke-width="2.5"/>'
    s += f'<path d="{tail}" fill="url(#sh{uid})" opacity=".6"/>'
    s += seam('M440,712 L890,740', c, op=.4)
    s += f'<rect x="838" y="724" width="70" height="104" rx="6" fill="{RED}" opacity=".9"/>'
    s += logo_c(640, 768, 200, c['logo'], rot=3)
    return frame(s, c, uid, floor=(560, 850, 360, 34))


def bucal(c, uid):
    # estuche
    s = '<rect x="640" y="430" width="300" height="300" rx="70" fill="#111"/>'
    s += '<rect x="640" y="430" width="300" height="300" rx="70" fill="url(#vsN)"/>'
    s += '<path d="M670,560 L910,560" stroke="#000" stroke-width="5" opacity=".7"/>'
    s += f'<path d="M640,520 Q640,430 730,430 L850,430 Q940,430 940,520 L940,555 L640,555 Z" fill="{RED}"/>'
    s += logo_c(790, 645, 210, '#ffffff')
    # protector bucal (herradura)
    outer = ('M150,560 Q140,330 330,300 Q370,294 400,294 Q430,294 470,300 Q660,330 650,560 '
             'Q648,610 600,612 L560,612 Q520,612 520,570 Q522,420 400,400 Q278,420 280,570 '
             'Q280,612 240,612 L200,612 Q152,610 150,560 Z')
    groove = 'M190,566 Q186,372 340,344 Q400,336 460,344 Q614,372 610,566'
    s += fill(outer, uid, c)
    s += f'<path d="{groove}" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="16" stroke-linecap="round"/>'
    s += f'<path d="{groove}" fill="none" stroke="{c["hi"]}" stroke-opacity=".5" stroke-width="3" stroke-linecap="round" transform="translate(0,-9)"/>'
    s += hl('M175,520 Q190,350 400,320 Q610,350 625,520', .22, 12)
    s += logo_c(400, 372, 120, c['logo'])
    return frame(s, c, uid, floor=(520, 780, 380, 34)).replace(
        '</defs>', f'''<linearGradient id="vsN" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient></defs>''', 1)


# ── Portadas (1600×700) ──────────────────────────────────────────────────────
def hero(kind):
    W, H = 1600, 700
    grad = f'''<defs><linearGradient id="h" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1b1b1e"/><stop offset="1" stop-color="#050506"/></linearGradient>
      <linearGradient id="r" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".85"/></linearGradient></defs>'''
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{grad}'
    s += f'<rect width="{W}" height="{H}" fill="url(#h)"/>'
    # franjas diagonales rojas a la derecha (no tapan el texto, que va a la izquierda)
    s += f'<path d="M1050,0 L1600,0 L1600,700 L760,700 Z" fill="url(#r)" opacity=".55"/>'
    s += f'<path d="M1240,0 L1300,0 L940,700 L880,700 Z" fill="{RED}" opacity=".9"/>'
    s += f'<path d="M1340,0 L1362,0 L1002,700 L980,700 Z" fill="#fff" opacity=".12"/>'
    if kind == 1:
        s += logo_c(1240, 360, 640, '#ffffff', opacity=.95)
    elif kind == 2:
        s += logo_c(1270, 360, 420, '#ffffff', opacity=.25, rot=-8)
    else:
        s += logo_c(1270, 360, 420, '#ffffff', opacity=.25, rot=8)
    s += '</svg>'
    return s


def embed(inner_svg, x, y, w):
    """Mete un mockup 1000×1000 dentro de otro SVG."""
    body = inner_svg.split('>', 1)[1].rsplit('</svg>', 1)[0]
    body = re.sub(r'<rect width="1000" height="1000" fill="url\(#bg\)"/>', '', body)
    sc = w / 1000
    return f'<g transform="translate({x},{y}) scale({sc})">{body}</g>'


PRODUCTS = {
    'remera-negra':  lambda: tee(COL['negro'], 'a'),
    'remera-blanca': lambda: tee(COL['blanco'], 'a'),
    'remera-roja':   lambda: tee(COL['rojo'], 'a'),
    'buzo-negro':    lambda: hoodie(COL['negro'], 'a'),
    'buzo-rojo':     lambda: hoodie(COL['rojo'], 'a'),
    'bermuda-negra': lambda: bermuda(COL['negro'], 'a'),
    'bermuda-roja':  lambda: bermuda(COL['rojo'], 'a'),
    'calza-corta':   lambda: calza(COL['negro'], 'a', False),
    'calza-larga':   lambda: calza(COL['negro'], 'a', True),
    'guantes-box':   lambda: guantes_box(COL['negro'], 'a'),
    'guantes-mma':   lambda: guantes_mma(COL['negro'], 'a'),
    'tibiales':      lambda: tibiales(COL['negro'], 'a'),
    'vendas':        lambda: vendas(COL['negro'], 'a'),
    'bucal':         lambda: bucal(COL['negro'], 'a'),
}


def render(name, svg, w):
    sp = os.path.join(OUT, 'svg', name + '.svg')
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    open(sp, 'w', encoding='utf-8').write(svg)
    png = f'/tmp/goa_{name}.png'
    subprocess.run(['rsvg-convert', '-w', str(w), sp, '-o', png], check=True)
    subprocess.run(['convert', png, '-background', '#111', '-flatten', '-quality', '86', '-strip',
                    os.path.join(OUT, name + '.jpg')], check=True)


if __name__ == '__main__':
    for name, fn in PRODUCTS.items():
        render(name, fn(), 1000)
    for k in (1, 2, 3):
        svg = hero(k)
        if k == 2:   # indumentaria: remera + buzo + bermuda a la derecha
            parts = [embed(tee(COL['rojo'], 'r'), 1010, 130, 470),
                     embed(hoodie(COL['negro'], 'n'), 830, 60, 470),
                     embed(bermuda(COL['blanco'], 'w'), 1180, 260, 400)]
            extra_defs = ''.join(defs(c, u).replace('<defs>', '').replace('</defs>', '')
                                 for c, u in ((COL['rojo'], 'r'), (COL['negro'], 'n'), (COL['blanco'], 'w')))
            svg = svg.replace('</defs>', extra_defs + '</defs>', 1).replace('</svg>', ''.join(parts) + '</svg>')
        if k == 3:   # equipamiento: guantes + tibiales
            parts = [embed(tibiales(COL['negro'], 't'), 1120, 120, 470),
                     embed(guantes_box(COL['negro'], 'g'), 860, 140, 500)]
            extra_defs = ''.join(defs(COL['negro'], u).replace('<defs>', '').replace('</defs>', '') for u in ('t', 'g', 'gb'))
            svg = svg.replace('</defs>', extra_defs + '</defs>', 1).replace('</svg>', ''.join(parts) + '</svg>')
        render(f'hero{k}', svg, 1600)
    print('ok')
