"""Small drawing helpers for window buttons and marks, shared by assets.py and moredraw.py."""
import os
from PIL import Image,ImageDraw,ImageFilter
A=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine','assets'))
Q=8
def canvas(s): return Image.new('RGBA',(s*Q,s*Q),(0,0,0,0))
def done(im,f): os.makedirs(os.path.dirname(f),exist_ok=True); im.resize((im.width//Q,im.height//Q),Image.LANCZOS).save(f)
# window buttons: 64 px pictures the title bar mod shrinks to the caption glyph size
def ring(fill,glyph,gcol,shape='circle',rim=None,gloss=False,lw=6,sz=17):
    im=canvas(64); d=ImageDraw.Draw(im); b=[2*Q,2*Q,62*Q,62*Q]
    if fill:
        if shape=='circle': d.ellipse(b,fill=fill,outline=rim,width=3*Q if rim else 0)
        else: d.rounded_rectangle(b,radius=(12 if shape=='round' else 0)*Q,fill=fill,outline=rim,width=4*Q if rim else 0)
    if gloss:
        g=canvas(64); e=ImageDraw.Draw(g); e.ellipse([12*Q,5*Q,52*Q,32*Q],fill=(255,255,255,150)); e.ellipse([14*Q,40*Q,50*Q,60*Q],fill=(255,255,255,80)); im=Image.alpha_composite(im,g.filter(ImageFilter.GaussianBlur(2*Q))); m=canvas(64); ImageDraw.Draw(m).ellipse(b,fill='white'); im.putalpha(Image.composite(im.getchannel('A'),Image.new('L',im.size,0),m.getchannel('A'))); d=ImageDraw.Draw(im)
    c=32; a,z=(c-sz)*Q,(c+sz)*Q; W=lw*Q
    if glyph=='x': d.line([a,a,z,z],fill=gcol,width=W); d.line([a,z,z,a],fill=gcol,width=W)
    if glyph=='-': d.line([a,c*Q,z,c*Q],fill=gcol,width=W)
    if glyph=='_': d.line([a,z-W//2,z,z-W//2],fill=gcol,width=W)
    if glyph=='o': d.rectangle([a,a,z,z],outline=gcol,width=W)
    if glyph=='+': d.line([a,c*Q,z,c*Q],fill=gcol,width=W); d.line([c*Q,a,c*Q,z],fill=gcol,width=W)
    if glyph=='^': d.line([a,(c+8)*Q,c*Q,(c-9)*Q,z,(c+8)*Q],fill=gcol,width=W,joint='curve')
    if glyph=='v': d.line([a,(c-8)*Q,c*Q,(c+9)*Q,z,(c-8)*Q],fill=gcol,width=W,joint='curve')
    if glyph=='d': d.line([a,c*Q,c*Q,a,z,c*Q,c*Q,z,a,c*Q],fill=gcol,width=W,joint='curve')
    return im
def setof(n,close,mini,maxi,rest=None,hover=None):
    for k,v in dict(close=close,minimize=mini,maximize=maxi,restore=rest or maxi).items(): done(ring(**v),f'{A}/buttons/{n}/{k}.png')
    for k,v in (hover or {}).items(): done(ring(**v),f'{A}/buttons/{n}/{k}_hover.png')
