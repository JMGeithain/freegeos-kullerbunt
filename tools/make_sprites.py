#!/usr/bin/env python3
"""Zeichnet alle Bilder von Kullerbunt und schreibt Kullerbunt/ksprite.goh
(und die Liste der Bloecke in kullerb.gp).

Jedes Bild wird aus Kreisen, Linien und Vielecken gezeichnet, und zwar in
drei Groessen: 1fach, 1,5fach und 2fach. Das Spiel nimmt die Groesse, die zum
Fenster passt. Jede Groesse gibt es zweimal:
  RGB-Satz  GEOS-Farbpalette, 256 Farben, weiche Kanten und Licht von links oben
  16er-Satz die 16 Standardfarben (fuer VGA)

Format: Lauflaengen mit einem Byte je Punkt, siehe row_code. So kann das
Programm die Bilder selbst und sehr schnell zusammensetzen.

Die Figuren stammen aus tools/make_art.py von Kullerbunt fuer GeoWorks 1.
Aufruf: python3 tools/make_sprites.py      (braucht numpy und pillow)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EGA = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]
# Zeichenfarben: Name, Farbe im 16er-Satz (GEOS-Index), Farbe im RGB-Satz
COLORS = [
    ('T',      None, None),               # durchsichtig
    ('BLACK',  0,  (34, 26, 44)),
    ('WHITE',  15, (255, 255, 255)),
    ('YELLOW', 14, (255, 216, 56)),
    ('AMBER',  6,  (224, 140, 24)),       # Rand von Sonne und Mond
    ('ORANGE', 12, (255, 150, 40)),
    ('RED',    12, (240, 62, 62)),
    ('DRED',   4,  (178, 20, 36)),
    ('CHEEK',  12, (255, 142, 122)),
    ('PINK',   12, (255, 128, 176)),
    ('GREEN',  2,  (40, 146, 62)),
    ('LGREEN', 10, (112, 216, 88)),
    ('BLUE',   1,  (36, 60, 160)),
    ('LBLUE',  9,  (78, 124, 246)),
    ('LCYAN',  11, (96, 222, 238)),
    ('MIST',   11, (178, 214, 244)),      # Schatten der Wolken
    ('VIOLET', 5,  (170, 76, 214)),
    ('LGREY',  7,  (204, 204, 204)),
    ('DGREY',  8,  (102, 102, 112)),
    ('EMPTY',  7,  (187, 187, 187)),      # verlorenes Herz
    ('SHOE',   9,  (64, 104, 232)),
    ('SHOEL',  11, (150, 200, 255)),
    ('CAPA',   12, (255, 153, 153)),      # Kappen des Pads: Licht, Mitte, Schatten
    ('CAPB',   12, (255, 51, 51)),
    ('CAPC',   4,  (204, 0, 0)),
]
for i, (n, _, _) in enumerate(COLORS): globals()[n] = i
IDX = np.array([0 if c[1] is None else c[1] for c in COLORS])
RGB = np.array([(0, 0, 0) if c[2] is None else c[2] for c in COLORS], float)
FLAT = {BLACK, CAPA, CAPB, CAPC, EMPTY, CHEEK}      # ohne Licht und Schatten
OS = 8                                    # so viele Teilpunkte je Bildpunkt
Z = 1.0                                   # Groesse, setzt main()

class C:
    """Zeichenflaeche; alle Masse in Bildpunkten der 1fachen Groesse"""
    def __init__(s, w, h):
        s.w, s.h = math.ceil(w*Z), math.ceil(h*Z); s.F = OS*Z
        s.im = Image.new('L', (s.w*OS, s.h*OS), T); s.d = ImageDraw.Draw(s.im)
    def b(s, b): x0,y0,x1,y1 = [v*s.F for v in b]; return [x0,y0,max(x0,x1-1),max(y0,y1-1)]
    def rect(s, x0,y0,x1,y1,c): s.d.rectangle(s.b((x0,y0,x1,y1)), fill=c)
    def ell(s, x,y,rx,ry,c,o=None,w=1.1):
        if o is not None: s.d.ellipse(s.b((x-rx-w,y-ry-w,x+rx+w,y+ry+w)), fill=o)
        s.d.ellipse(s.b((x-rx,y-ry,x+rx,y+ry)), fill=c)
    def rnd(s, x0,y0,x1,y1,r,c,o=None,w=1.1):
        if o is not None: s.d.rounded_rectangle(s.b((x0-w,y0-w,x1+w,y1+w)), (r+w)*s.F, fill=o)
        s.d.rounded_rectangle(s.b((x0,y0,x1,y1)), r*s.F, fill=c)
    def poly(s, pts, c, o=None, w=1.1):
        if o is not None:
            q = pts + pts[:2]
            for i in range(0, len(pts), 2): s.line(q[i:i+4], 2*w, o)
        s.d.polygon([v*s.F for v in pts], fill=c)
    def line(s, pts, w, c):
        s.d.line([v*s.F for v in pts], fill=c, width=max(1, round(w*s.F)))
        for i in range(0, len(pts), 2): s.ell(pts[i], pts[i+1], w/2, w/2, c)
    def arc(s, x,y,rx,ry,a0,a1,w,c):
        p = []
        for i in range(17):
            a = math.radians(a0+(a1-a0)*i/16); p += [x+rx*math.cos(a), y+ry*math.sin(a)]
        s.line(p, w, c)

    def small16(s, bias=1.3):
        """16 Farben: je Punkt gewinnt die haeufigste Farbe. -1 = durchsichtig"""
        a = np.asarray(s.im).reshape(s.h,OS,s.w,OS).transpose(0,2,1,3).reshape(s.h,s.w,OS*OS)
        n = np.stack([(a==c).sum(2) for c in range(len(COLORS))],2).astype(float); n[:,:,BLACK] *= bias
        k = n.argmax(2); return np.where(k == T, -1, IDX[k])
    def small_rgb(s):
        """RGB: Mittelwert der Farben, dazu Licht von links oben"""
        a = np.asarray(s.im); col = RGB[a].copy()
        for c in np.unique(a):
            if c == T or c in FLAT: continue
            m = Image.fromarray(np.where(a == c, 255, 0).astype(np.uint8))
            b = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2*s.F))).astype(float)/255
            gy, gx = np.gradient(b); light = np.clip((gx+gy)*s.F*2.2, -1, 1)[...,None]
            lit = np.where(light > 0, col+(255-col)*light*.55, col*(1+light*.42))
            if c == WHITE: lit = np.where(light < 0, col+(np.array((176,204,240))-col)*-light*.9, col)
            col = np.where((a == c)[...,None], lit, col)
        op = (a != T).astype(float)
        sh = lambda v: v.reshape(s.h,OS,s.w,OS,-1).sum((1,3))
        n = sh(op); rgb = sh(col*op[...,None])/np.maximum(n,1)
        return rgb, n[...,0] >= OS*OS/2

# ------------------------------------------------------------------ Figuren
def ball(f):
    """Kuller, die Kugel: rollt, also dreht sich das Gesicht"""
    c = C(14,14); c.ell(7,7,5.7,5.7,YELLOW,BLACK,1.0); a = f*math.pi/4
    def r(x,y): return 7+x*math.cos(a)-y*math.sin(a), 7+x*math.sin(a)+y*math.cos(a)
    for x in (-2.3,2.3): c.ell(*r(x,-1.3),1.0,1.4,BLACK)
    p = []
    for k in range(7):
        t = math.radians(25+130*k/6); p += r(3.2*math.cos(t), .3+3.0*math.sin(t))
    c.line(p, 1.0, DRED); return c

def sun():
    c = C(64,64)
    for k in range(12):
        a = k*math.pi/6; b = .17
        c.poly([32+20*math.cos(a-b),32+20*math.sin(a-b),32+30*math.cos(a),32+30*math.sin(a),32+20*math.cos(a+b),32+20*math.sin(a+b)], ORANGE if k%2 else YELLOW)
    c.ell(32,32,19,19,YELLOW,AMBER,1.2); c.ell(24.5,24,4,2.6,WHITE)
    for x in (25,39): c.ell(x,29,2.2,3.2,BLACK); c.ell(x-.6,27.8,.8,1,WHITE)
    c.ell(21,37,3.2,2.2,CHEEK); c.ell(43,37,3.2,2.2,CHEEK)
    c.arc(32,34,7,7,20,160,1.8,BLACK); return c

def moon():
    c = C(64,64); c.ell(32,32,20,20,YELLOW,AMBER,1.2); c.ell(41,26,17,17,T)
    c.arc(21,34,3,2.4,10,170,1.4,BLACK); c.arc(26,43,3.4,2.4,10,160,1.4,DRED); c.ell(18.5,40,2.4,1.6,CHEEK); return c

def cloud():
    c = C(72,34); parts = ((16,22,12,9),(30,14,13,12),(47,16,12,11),(58,23,11,8))
    for x,y,a,b in parts: c.ell(x,y,a+1,b+1,MIST)
    c.rnd(8,20,66,32,6,MIST)
    for x,y,a,b in parts: c.ell(x,y-.8,a-.6,b-.6,WHITE)
    c.rnd(9,19,65,29,5,WHITE)
    c.arc(29,20,2.4,2,190,350,1.3,DGREY); c.arc(42,20,2.4,2,190,350,1.3,DGREY); c.arc(35.5,22,3,2.4,20,160,1.3,DGREY)
    c.ell(25,24,2.2,1.4,CHEEK); c.ell(46,24,2.2,1.4,CHEEK); return c

def flower(col, f):
    c = C(18,30); dx = (0,-1.4,1.4)[f]
    c.line([9,29,9+dx*.4,20,9+dx,10],1.8,GREEN); c.ell(5.5,24,3.2,1.6,GREEN); c.ell(12.5,22,3.2,1.6,GREEN)
    for g,(r,cc) in enumerate(((3.8,BLACK),(3.0,col))):
        for k in range(5):
            a = k*2*math.pi/5-math.pi/2; c.ell(9+dx+4.2*math.cos(a),8+4.2*math.sin(a),r,r,cc)
    c.ell(9+dx,8,2.9,2.9,YELLOW,AMBER,.6); return c

def fly(f):
    c = C(24,20); w = 8 if f==0 else 3.6
    for s in (-1,1):
        c.ell(12+s*(w*.62+.6),7,w*.62,5,PINK,BLACK,.9); c.ell(12+s*(w*.5+.6),14,w*.5,3.8,YELLOW,BLACK,.9)
        c.ell(12+s*(w*.62+.6),7,w*.25,2,WHITE); c.line([12,5,12+s*3,1.4],.9,BLACK)
    c.rnd(11,4,13,17,1,BLACK); return c

def twinkle(n):
    c = C(10,10); r = (2,3.4,5)[n]; q = (.8,1.1,1.4)[n]
    c.poly([5,5-r,5+q,5,5,5+r,5-q,5],WHITE); c.poly([5-r,5,5,5-q,5+r,5,5,5+q],WHITE); c.ell(5,5,1,1,YELLOW if n else WHITE); return c

SHARD = [(RED,DRED),(ORANGE,AMBER),(YELLOW,AMBER),(LGREEN,GREEN),(LCYAN,BLUE),(LBLUE,BLUE),(PINK,VIOLET),(LGREY,DGREY),(YELLOW,VIOLET)]
def shard(i, n):
    c = C(10,10); a = n*math.pi/4; q = []
    for k in range(4): q += [5+3.4*math.cos(a+k*math.pi/2), 5+3.4*math.sin(a+k*math.pi/2)]
    c.poly(q, SHARD[i][0], SHARD[i][1], .8); c.ell(4.2,4,1,1,WHITE); return c

def poff(n):
    c = C(40,28); r = (5,9,12.5,14)[n]
    for k in range(8):
        a = k*math.pi/4+.3; x = 20+r*1.2*math.cos(a); y = 14+r*.8*math.sin(a); s = (4,3.4,2.4,1.2)[n]
        if k%2: c.ell(x,y,s,s,WHITE)
        else: c.poly([x,y-s*1.2,x+s*.4,y-s*.3,x+s*1.2,y,x+s*.4,y+s*.3,x,y+s*1.2,x-s*.4,y+s*.3,x-s*1.2,y,x-s*.4,y-s*.3],YELLOW)
    return c

def hart(c, x, y, on, s=1.0):
    col, o = (RED,DRED) if on else (EMPTY,DGREY)
    def h(m,cc):
        c.ell(x+5*s,y+5.6*s,(3.2+m)*s,(3.2+m)*s,cc); c.ell(x+11*s,y+5.6*s,(3.2+m)*s,(3.2+m)*s,cc)
        c.poly([x+(1.9-m)*s,y+7*s,x+(14.1+m)*s,y+7*s,x+8*s,y+(13.4+m*1.3)*s],cc)
    h(1.1,o); h(0,col)
    if on: c.ell(x+4.6*s,y+4.8*s,1.3*s,1.1*s,WHITE)
def heart(on): c = C(16,16); hart(c,0,0,on); return c

def item(n):
    c = C(26,26)
    c.ell(13,13,11.4,11.4,(LGREEN,LBLUE,LCYAN,WHITE,VIOLET)[n],BLACK,1.1); c.arc(13,13,9,9,195,255,1.6,WHITE)
    if n == 0:                               # breites Pad
        c.rnd(5,10.5,21,15.5,2.4,RED,BLACK,.9)
        c.poly([2.6,13,6,9.6,6,16.4],WHITE,BLACK,.5); c.poly([23.4,13,20,9.6,20,16.4],WHITE,BLACK,.5)
    elif n == 1:                             # drei Kugeln
        for x,y in ((13,8.4),(8.4,16),(17.6,16)): c.ell(x,y,3.4,3.4,YELLOW,BLACK,.9)
    elif n == 2:                             # Schnecke
        c.rnd(5,17,20,20,1.4,YELLOW,BLACK,.8); c.line([19,18,20.6,12],2,YELLOW)
        c.ell(12,14,5,5,RED,BLACK,.9); c.arc(12,14,2.6,2.6,0,290,1.2,BLACK); c.ell(20.8,11.4,1,1,BLACK)
    elif n == 3: hart(c,5,5.4,1)
    else:                                    # Stern
        p = []
        for k in range(10):
            r = 8 if k%2==0 else 3.7; t = k*math.pi/5-math.pi/2; p += [13+r*math.cos(t),13.4+r*math.sin(t)]
        c.poly(p,YELLOW,BLACK,.7)
    return c

# ---- Gesichter der Steine, Mitte bei 10, 7
def face(k):
    """0-2 Blick links/geradeaus/rechts, 3 blinzelt, 4 schlaeft"""
    c = C(20,13)
    if k == 4:
        c.arc(4.6,5.6,2.6,1.6,10,170,1.1,BLACK); c.arc(15.4,5.6,2.6,1.6,10,170,1.1,BLACK); c.ell(10,10,1.4,1.3,BLACK); return c
    for x in (5.4,14.6):
        if k == 3: c.arc(x,6,2.5,1.4,190,350,1.1,BLACK)
        else: c.ell(x,5,3.0,3.8,WHITE,BLACK,.6); c.ell(x+(k-1)*1.3,5.4,1.5,2.1,BLACK); c.ell(x+(k-1)*1.3-.5,4.6,.5,.6,WHITE)
    c.arc(10,8,3.2,3.2,15,165,1.6,BLACK); return c
def crack():
    c = C(9,13); c.line([5,.8,3,4,6,7,3.4,12],1.1,DGREY); c.line([6,7,8,8.6],.9,DGREY); return c

# ---- Pad "Hopsa": Kappen links und rechts, Schuh, Augen, Mund
def cap(right):
    c = C(12,14); c.d.rounded_rectangle(c.b((0,0,24,14)), 4.6*c.F, fill=BLACK)
    m = Image.new('L', c.im.size, 0); ImageDraw.Draw(m).rounded_rectangle(c.b((1,1,23,13)), 3.8*c.F, fill=255)
    q = C(12,14); q.rect(0,0,12,14,CAPB); q.rect(0,0,12,3,CAPA); q.rect(0,9,12,14,CAPC); q.ell(4.6,4.2,2.2,1.1,WHITE); q.rect(11,0,12,14,BLACK)
    c.im.paste(q.im, (0,0), m)
    if right: c.im = c.im.transpose(Image.FLIP_LEFT_RIGHT)
    return c
def shoe():
    c = C(16,9); c.rnd(1,1,15,7.6,3,SHOE,BLACK,1); c.rect(1.4,6,14.6,7.6,WHITE); c.ell(5.5,2.8,2.6,1,SHOEL); return c
def eyes(k):
    """0-2 Blick, 3 blinzelt"""
    c = C(28,14)
    for x in (7,21):
        c.ell(x,7,5.4,5.8,YELLOW if k == 3 else WHITE,BLACK,1)
        if k == 3: c.arc(x,7,4,2,10,170,1.3,BLACK)
        else: c.ell(x+(k-1)*2.4,7.6,2.4,3,BLUE); c.ell(x+(k-1)*2.4,7.9,1.4,1.9,BLACK); c.ell(x+(k-1)*2.4-.8,6.4,.8,.9,WHITE)
    return c
def mouth(k):
    c = C(10,6)
    if k == 0: c.arc(5,.8,3.6,3.4,15,165,1.7,BLACK)
    elif k == 1: c.arc(5,5.2,3.4,3.2,200,340,1.7,BLACK)      # traurig
    else: c.ell(5,2.6,3,2.2,DRED,BLACK,.8)                 # offen: Hoppla!
    return c

# ---- Schriftzug: jeder Buchstabe aus dicken Strichen, einzeln huepfend
LET = {'K':(26,[[4,3,4,33],[21,4,5,19],[10,17,22,33]]), 'u':(24,[[4,13,4,25,7,31,12,33,17,31,20,25],[20,13,20,33]]),
 'l':(12,[[5,2,5,33]]), 'e':(25,[[5,23,20,22,19,16,13,13,7,15,4,22,6,30,13,33,20,30]]),
 'r':(19,[[4,13,4,33],[4,20,9,14,15,14]]), 'b':(24,[[4,2,4,33],[4,19,10,13,17,15,20,23,17,31,10,33,4,28]]),
 'n':(24,[[4,13,4,33],[4,20,9,14,15,14,19,19,20,33]]), 't':(19,[[8,4,8,28,11,33,15,32],[3,13,15,13]])}
WORD = 'Kullerbunt'
LCOL = [RED,YELLOW,LGREEN,LCYAN,LBLUE]
def lwidth(ch): return (LET[ch][0]+9)//2*2
def letter(ch, col):
    c = C(lwidth(ch),46); st = LET[ch][1]
    for d,cc,ww in ((2,BLACK,10.5),(0,BLACK,10.5),(0,WHITE,8.4),(0,col,6)):
        for s in st: c.line([v+4+(d if i%2 else 0) for i,v in enumerate(s)], ww, cc)
    return c

def sprites():
    S = {}
    for f in range(8): S['BALL%d'%f] = ball(f)
    S['SUN'] = sun(); S['MOON'] = moon(); S['CLOUD'] = cloud()
    for i,col in enumerate((RED,WHITE,LBLUE)):
        for f in range(3): S['FLOW%d%d'%(i,f)] = flower(col,f)
    for f in range(2): S['FLY%d'%f] = fly(f)
    for f in range(3): S['TWK%d'%f] = twinkle(f)
    for i in range(9):
        for f in range(2): S['SH%d%d'%(i,f)] = shard(i,f)
    for f in range(4): S['POF%d'%f] = poff(f)
    for f in range(2): S['HEART%d'%f] = heart(f)
    for f in range(5): S['ITEM%d'%f] = item(f)
    for f in range(5): S['FACE%d'%f] = face(f)
    S['CRACK'] = crack(); S['CAPL'] = cap(0); S['CAPR'] = cap(1); S['SHOE'] = shoe()
    for f in range(4): S['EYES%d'%f] = eyes(f)
    for f in range(3): S['MOUTH%d'%f] = mouth(f)
    for i,ch in enumerate(WORD): S['LOGO%d'%i] = letter(ch,LCOL[i%5])
    return S

# ------------------------------------------------------------ Lauflaengen
# 8 Bit: Indizes 16..31 Grautoene, 40..255 der Farbwuerfel 6 x 6 x 6.
# Reines Weiss ist 31; Nummer 255 bleibt frei (im Programm "durchsichtig").
PAL8 = np.array([(17*i,)*3 for i in range(16)]+[(51*r,51*g,51*b) for r in range(6) for g in range(6) for b in range(6)],float)
PAL8_NR = np.array(list(range(16,32))+list(range(40,256)))
def to8(rgb):
    w = np.array((.30,.59,.11))**.5
    d = (((rgb[:,:,None,:]-PAL8[None,None])*w)**2).sum(3); return PAL8_NR[d.argmin(2)]

def row_code(r):
    """eine Zeile: 1..63 = so viele Punkte frei, 64..127 = n-63 mal die
    folgende Farbe, 128..255 = n-127 einzelne Farben folgen, 0 = Ende"""
    r = [int(v) for v in r]; out, i, n = [], 0, len(r)
    while n and r[n-1] < 0: n -= 1
    def run(i):
        j = i
        while j < n and r[j] == r[i]: j += 1
        return j-i
    while i < n:
        k = run(i)
        if r[i] < 0: k = min(k,63); out.append(k); i += k; continue
        if k >= 3: k = min(k,64); out += [63+k, r[i]]; i += k; continue
        j = i
        while j < n and j-i < 128 and r[j] >= 0 and run(j) < 3: j += 1
        out += [127+j-i]+r[i:j]; i = j
    return out+[0]

def packed(pix):
    """pix: Farbnummern, -1 = durchsichtig -> Tabelle der Zeilenanfaenge
    (je 2 Byte, ab Chunkanfang), dann die Zeilen"""
    assert pix.max() < 255; h = pix.shape[0]; tab, dat = [], []
    for r in pix: o = 2*h+len(dat); tab += [o&255,o>>8]; dat += row_code(r)
    return tab+dat

HEAD = """/***********************************************************************
 *
 *  PROJEKT:   Kullerbunt 1.2 fuer FreeGEOS
 *  DATEI:     ksprite.goh  -  alle Bilder
 *
 *  ERZEUGT von tools/make_sprites.py - nicht von Hand aendern.
 *
 *  Jeder Chunk beginnt mit der Lage seiner Zeilen (je ein Wort), dann
 *  folgen die Zeilen als Lauflaengen; Aufbau siehe DrawRuns in kmal.goh.
 *  Der Name sagt, zu welchem Satz ein Bild gehoert:
 *  A = 256 und mehr Farben, B = 16 Farben; 2, 3, 4 = Groesse 1fach,
 *  1,5fach, 2fach (wie die Variable sz im Programm).
 *
 ***********************************************************************/

"""
def main():
    global Z
    root = Path(__file__).resolve().parent.parent
    sets = {}
    for z in (2,3,4): Z = z/2; sets[z] = sprites()
    names = list(sets[2])
    out = [HEAD, '/* Nummern der Bilder (Index in sprTab und sprSize) */\n']
    out += ['#define SP_%-8s %d\n'%(n,i) for i,n in enumerate(names)]
    out.append('#define SP_NUM      %d\n\n'%len(names))
    x = 0; xs = []
    for ch in WORD: xs.append(x); x += lwidth(ch)-7
    out.append('/* Schriftzug: linke Kante jedes Buchstabens und ganze Breite, 1fach */\n#define LOGO_N      %d\n#define LOGO_W      %d\nstatic const byte logoX[LOGO_N] = { %s };\n\n'%(len(WORD),x+7,', '.join(map(str,xs))))
    res = []; prev = {}
    for tag, bits in (('A',8),('B',4)):
        for z in (2,3,4):
            blk, size, body = 0, 0, []
            def flush():
                nonlocal blk, size, body
                if not body: return
                nm = 'Spr%s%d%d'%(tag,z,blk); res.append(nm)
                out.append('@start %s, data;\n\n'%nm+''.join(body)+'@end %s;\n\n'%nm); blk += 1; size = 0; body = []
            for n in names:
                c = sets[z][n]
                if bits == 8: rgb, op = c.small_rgb(); pix = np.where(op, to8(rgb), -1)
                else: pix = c.small16()
                prev[tag,z,n] = pix; d = packed(pix)
                if size+len(d) > 8000: flush()          # GEOS mag Bloecke bis 8 KB: leichter auszulagern
                body.append('@chunk byte %s%d_%s[] = {\n'%(tag,z,n)+',\n'.join('    '+','.join(map(str,d[i:i+20])) for i in range(0,len(d),20))+'\n};\n\n')
                size += len(d)
            flush()
    out.append('/* Verweise auf die Bilder: [0] = 16 Farben, [1] = mehr; [sz - 2] */\nstatic const optr sprTab[2][3][SP_NUM] = {\n')
    for tag in 'BA':
        out.append('  {\n')
        for z in (2,3,4): out.append('   {\n'+',\n'.join('    '+', '.join('@%s%d_%s'%(tag,z,n) for n in names[i:i+5]) for i in range(0,len(names),5))+'\n   },\n')
        out.append('  },\n')
    out.append('};\n\n/* Breite und Hoehe, damit zum Rechnen kein Bild geladen werden muss */\nstatic const byte sprSize[3][SP_NUM][2] = {\n')
    for z in (2,3,4): out.append('  {\n'+',\n'.join('    '+', '.join('{%d,%d}'%(sets[z][n].w,sets[z][n].h) for n in names[i:i+8]) for i in range(0,len(names),8))+'\n  },\n')
    out.append('};\n')
    (root/'Kullerbunt/ksprite.goh').write_text(''.join(out), newline='\n')
    gp = root/'Kullerbunt/kullerb.gp'; txt = gp.read_text(); a, rest = txt.split('# >>> Bilder\n'); _, e = rest.split('# <<< Bilder\n')
    gp.write_text(a+'# >>> Bilder\n'+''.join('resource %-12s lmem read-only shared\n'%r for r in res)+'# <<< Bilder\n'+e, newline='\n')
    print(len(res), 'Bloecke in kullerb.gp eingetragen')
    # Kontrollbogen: 1fach und 2fach, je viele und 16 Farben
    pal = {16+i:(17*i,)*3 for i in range(16)}; pal.update({40+36*r+6*g+b:(51*r,51*g,51*b) for r in range(6) for g in range(6) for b in range(6)})
    pal.update({i:c for i,c in enumerate(EGA)}); lut = np.array([pal.get(i,(0,0,0)) for i in range(256)],np.uint8)
    sheet = np.full((2000,900,3),(110,170,220),np.uint8); y = m = 0
    for tag,z in (('A',4),('B',4),('A',2),('B',2)):
        x = 0; y += m+6; m = 0
        for n in names:
            p = prev[tag,z,n]; h,w = p.shape
            if x+w > 900: x = 0; y += m+2; m = 0
            t = sheet[y:y+h,x:x+w]; t[:] = np.where(p[...,None] < 0, t, lut[np.maximum(p,0)]); x += w+3; m = max(m,h)
    Image.fromarray(sheet[:y+m+4]).save(root/'bilder/figuren.png')
if __name__ == '__main__': main()
