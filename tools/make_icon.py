#!/usr/bin/env python3
"""Programmsymbol von Kullerbunt: Kuller huepft vom Pad, darueber drei Steine.
Benutzt die Zeichenfunktionen aus make_sprites.py.

Erzeugt Kullerbunt/kicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit Maske),
icon/kullerbunt-64x40.pcx zum Nachbearbeiten im Icon-Editor und
icon/vorschau.png.   Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image
import numpy as np
import make_sprites as m

def icon(w, h):
    if w == 15:                                 # Werkzeug: nur Kuller
        m.Z = 1; c = m.C(15,15); c.ell(7.5,7.5,6.4,6.4,m.YELLOW,m.BLACK,1)
        for x in (5,10): c.ell(x,6,1,1.5,m.BLACK)
        c.arc(7.5,7.4,3.6,3.4,20,160,1.1,m.DRED); return c.small16()
    m.Z = h/40; c = m.C(64,40)
    for x,col in ((3,m.RED),(23,m.LGREEN),(43,m.LBLUE)):
        c.rnd(x,2,x+18,12,2,col,m.BLACK,1); c.rect(x+2,3,x+9,4,m.WHITE)
        for d in (4,10): c.rect(x+d,5,x+d+4,10,m.WHITE); c.rect(x+d+2,7,x+d+4,10,m.BLACK)
    c.ell(45,20.5,6,6,m.YELLOW,m.BLACK,1); c.ell(43,19,1,1.4,m.BLACK); c.ell(47.4,19,1,1.4,m.BLACK); c.arc(45,20.5,3.2,3,20,160,1.1,m.DRED)
    c.rnd(8,30,56,38,3.4,m.YELLOW,m.BLACK,1); c.rnd(8,30,16,38,3.4,m.RED); c.rnd(48,30,56,38,3.4,m.RED)
    for x in (26,38): c.ell(x,30.5,4,4.4,m.WHITE,m.BLACK,1); c.ell(x+1.4,30,1.6,2,m.BLUE)
    return c.small16(1.1)

def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h, w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(q),0) for q in r]+[0]*(w&1); out += [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
    return out

root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Kullerbunt-Symbol (Steine, Kugel, Pad) */\n\n']; pics = []
for name,size,style,w,h in (('KLargeIconMoniker','large','icon',64,40),('KSmallIconMoniker','standard','icon',48,30),
                            ('KTinyIconMoniker','tiny','icon',32,20),('KMiniIconMoniker','tiny','tool',15,15)):
    p = icon(w,h); assert p.shape == (h,w), p.shape; pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n'%(name,size,style,w,h,len(d)+6,w,h,
               ',\n'.join('\t\t'+', '.join('0x%02x'%v for v in d[i:i+16]) for i in range(0,len(d),16))))
(root/'Kullerbunt/kicon.goh').write_text(''.join(out), newline='\n')
im = Image.fromarray(np.where(pics[0] < 0, 15, pics[0]).astype(np.uint8), 'P'); im.putpalette(sum(map(list,m.EGA),[])+[0]*720)
im.save(root/'icon/kullerbunt-64x40.pcx')
sheet = Image.new('RGB',(840,176),(170,170,170)); x = 8
for p in pics:
    a = np.array(m.EGA,np.uint8)[np.maximum(p,0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4,p.shape[0]*4),0); sheet.paste(i,(x,8)); x += i.width+20
sheet.crop((0,0,x,176)).save(root/'icon/vorschau.png')
