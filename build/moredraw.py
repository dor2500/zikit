"""Draws the wallpaper, window buttons and mark of every look in more.py. Everything is computed here, no outside pictures. python build/moredraw.py [ids]"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import walls as w
from draw import ring,setof,canvas,done,Q,A
from more import ROWS,OLD,lum,mixc
W,H,U,V,X,Y=w.W,w.H,w.U,w.V,w.X,w.Y; hx=w.hx; AR=W/H; fl=lambda c:np.broadcast_to(hx(c),(H,W,3)).copy(); dist=lambda cx,cy:np.sqrt(((U-cx)*AR)**2+(V-cy)**2)
rgb=lambda c,a=255:tuple(int(c[i:i+2],16) for i in(1,3,5))+(a,)
def art(kind,n,p,sd):
    bg,pan,fg,ac,a2=p; r=np.random.RandomState(sd); dk=lum(bg)<128; far=mixc(bg,ac,.35); deep=mixc(bg,'#000000',.35) if dk else mixc(bg,ac,.18); lit=mixc(ac,'#ffffff',.35)
    if kind=='ribbons': return w.ribbons(n,[deep,bg,far],[ac,a2,lit,mixc(ac,bg,.4),a2],sd,.10+.08*r.rand(),.5,.22+.08*r.rand(),.62,(r.rand()-.5)*.7)
    if kind=='peaks': return w.peaks(n,[deep,mixc(bg,ac,.4),mixc(a2,'#ffffff',.25)],[mixc(ac,bg,t) for t in(.35,.5,.65,.8,.95)],sd,(.3+.4*r.rand(),.42,.24,mixc(a2,'#ffffff',.5),.55),500 if dk else 0)
    if kind=='hills': return w.hills(n,[mixc(bg,a2,.35),mixc(a2,'#ffffff',.35),mixc(ac,'#ffffff',.6)],[([mixc(a2,ac,.2),mixc(a2,bg,.4)],.42,.12),([ac,mixc(ac,bg,.45)],.56,.13),([mixc(ac,bg,.35),mixc(bg,'#000000',.15) if dk else mixc(ac,bg,.75)],.72,.11),([mixc(ac,bg,.7),deep],.88,.07)],sd)
    if kind=='lowpoly': return w.lowpoly(n,[deep,mixc(bg,ac,.4),ac,mixc(a2,bg,.3)],sd,250,16)
    if kind=='bubbles': return w.bubbles(n,[deep,bg,far],[ac,a2,lit,pan],sd,30)
    if kind=='petals': return w.petals(n,[deep,bg,deep],[mixc(ac,bg,.75),mixc(ac,bg,.35),ac,a2],dk)
    if kind=='dunes': return w.hills(n,[mixc(ac,'#ffffff',.75),mixc(a2,'#ffffff',.55),bg],[([mixc(a2,'#ffffff',.35),mixc(a2,ac,.25)],.48,.10),([a2,mixc(a2,ac,.5)],.60,.12),([mixc(ac,'#ffffff',.18),ac],.74,.10),([ac,mixc(ac,'#000000',.35)],.90,.07)],sd,.004,(.72,.24,.13,'#ffffff',.8))
    w.save(n,globals()['a_'+kind](bg,pan,fg,ac,a2,r,dk,deep,lit,sd))
def a_flat(bg,*a): return w.grad([bg,mixc(bg,'#000000',.10)],V)
def a_frame(bg,pan,fg,ac,*a): return w.mix(fl(ac),fl(bg),((U>.09)&(U<.91)&(V>.14)&(V<.86)).astype(np.float32))
def a_checker(bg,pan,fg,ac,*a):
    img=w.mix(fl(bg),fl(mixc(bg,'#ffffff',.10)),((X//90+Y//90)%2)*w.smooth(.35,1,V)); d=dist(.5,.46); q=(((np.arctan2(V-.46,(U-.5)*AR)*6/np.pi)//1)+(d*26)//1)%2
    return w.mix(img,np.where(q[...,None]>0,hx('#ffffff'),hx(ac)),w.smooth(.24,.238,d))
def a_weave(bg,pan,fg,ac,a2,*a): t=(np.sin(X*.09)*np.sin(Y*.09)+np.sin((X+Y)*.045)*.5)*.5+.5; return w.mix(w.grad([mixc(bg,'#ffffff',.08),mixc(bg,'#000000',.12)],V),fl(mixc(bg,a2,.3)),t*.45)
def a_pixels(bg,pan,fg,ac,a2,r,dk,deep,lit,sd):
    h=(w.noise(sd,6,10)*.55+w.noise(sd+1,14,24)*.3)+V*.75-.25; s=40; h=h[(Y//s*s).astype(int),(X//s*s).astype(int)]; return np.stack([hx(x) for x in(bg,pan,ac,fg)])[np.clip((h*4).astype(int),0,3)]
def a_rings(bg,pan,fg,ac,a2,r,dk,deep,*a): d=dist(.72,.62); t=.5+.5*np.sin(d*70); return w.glow(w.mix(w.grad([deep,bg,mixc(bg,ac,.22)],1-V),fl(ac),t**6*np.exp(-d*1.5)*.55),.72,.62,.16,a2,.55 if dk else .0)
def a_strata(bg,pan,fg,ac,a2,r,*a):
    img=w.grad([mixc(bg,ac,.08),bg],V)
    for i,c in enumerate([mixc(ac,bg,.75),mixc(a2,bg,.6),mixc(ac,bg,.45),mixc(a2,bg,.25),ac,a2,mixc(ac,bg,.6)]):
        d=V-(.50+i*.068+.035*np.sin(U*(3+i*.7)+r.rand()*6)+.012*np.sin(U*17+r.rand()*6)); img=img*(1-.22*np.exp(-np.clip(-d,0,9)*40)*(d<0))[...,None]; img=w.mix(img,fl(c),w.smooth(0,.0015,d))
    return img
def a_waves(bg,pan,fg,ac,a2,r,dk,*a):
    img=w.grad([mixc(bg,a2,.25),mixc(bg,ac,.25),bg],V)
    for i in range(9):
        d=V-(.42+i*.068+.03*np.sin(U*(9-i*.5)+r.rand()*6)+.016*np.sin(U*21+r.rand()*6)); img=w.mix(img,fl(mixc(mixc(ac,a2,(i%3)/2.5),bg,.15+.08*i)),w.smooth(0,.002,d)*.86); img=img+hx(fg if dk else '#ffffff')*(np.exp(-(d/.0032)**2)*.30)[...,None]
    return img
def a_forest(bg,pan,fg,ac,a2,r,*a):
    img=w.grad([mixc(a2,'#ffffff',.25),mixc(a2,bg,.35)],V); x=np.arange(W)
    for i in range(5):
        base=.52+.11*i; y=(base+.012*np.sin(x/W*(7+i*3)+i*2)).astype(np.float32); s=26+i*20
        for cx in np.arange(-s,W+s,s*1.05):
            cx+=r.randint(-s//3,s//3); hh=(.085+.05*i)*(.5+.75*r.rand()); half=s*(.42+.22*r.rand()); dx=np.abs(x-cx)/half; step=dx*5; tier=(np.floor(step)+np.minimum((step%1)*1.7,1))/5; y=np.minimum(y,np.where(dx<1,base-hh*(1-tier),2))
        d=V-y[None,:].astype(np.float32); img=w.mix(img,fl(mixc(mixc(a2,ac,.55),mixc(bg,'#000000',.35),i/4)),w.smooth(0,.0015,d)); img=w.mix(img,fl(mixc(a2,'#ffffff',.3)),np.exp(-((V-base-.07)/.045)**2)*.30*(1-i/4.5))
    return img
def a_sea(bg,pan,fg,ac,a2,r,dk,*a):
    hz=.60; sky=w.grad([mixc(bg,ac,.45),mixc(ac,a2,.4),mixc(a2,'#ffffff',.35)] if dk else [mixc(ac,'#ffffff',.55),mixc(a2,'#ffffff',.55),mixc(a2,'#ffffff',.85)],V/hz); img=w.glow(sky,.5,hz-.07,.17,'#fff2d0' if dk else '#ffffff',.8)
    img=w.mix(img,fl('#fff3d6' if dk else '#ffffff'),w.smooth(.082,.080,dist(.5,hz-.07))*.95); sea=w.grad([mixc(ac,a2,.45),mixc(ac,bg,.45),mixc(bg,'#000000',.2)] if dk else [mixc(ac,a2,.45),ac,mixc(ac,fg,.5)],(V-hz)/(1-hz)); t=np.sin(np.clip(V-hz,0,1)**.6*190+4*np.sin(U*9+V*30))
    sea=sea+hx('#fff0d0')*(np.exp(-((U-.5)/(.05+.35*np.clip(V-hz,0,1)))**2)*(t>.15)*.42)[...,None]; img=w.mix(img,sea,w.smooth(0,.0015,V-hz)); x=0; c=hx(mixc(bg,'#000000',.45) if dk else mixc(ac,fg,.35)); b=int(hz*H)
    while x<W:
        bw=r.randint(26,84); bh=int((.02+.16*r.rand()**2)*(1 if x>W*.62 or x<W*.30 else .25)*H); img[b-bh:b,x:x+bw]=c
        if dk:
            for wy in range(b-bh+8,b-6,14):
                for wx in range(x+6,min(x+bw-6,W-6),12):
                    if r.rand()<.33: img[wy:wy+5,wx:wx+5]=hx('#ffd98a')
        x+=bw+r.randint(0,14)
    return img
def a_city(bg,pan,fg,ac,a2,r,dk,deep,*a):
    img=w.glow(w.grad([deep,mixc(bg,ac,.35),mixc(a2,bg,.35)],V*1.2),.68,.42,.25,ac,.5)
    for i in range(4):
        x=0; c=hx(mixc(mixc(bg,ac,.35),mixc(bg,'#000000',.6),i/3))
        while x<W:
            bw=r.randint(60+i*20,170+i*36); top=int(H*(.30+.11*i+.24*r.rand())); img[top:,x:x+bw]=c; k=hx([ac,a2,fg][r.randint(3)])
            for wy in range(top+16,H,22):
                for wx in range(x+12,min(x+bw-12,W-10),20):
                    if r.rand()<.10+.05*i: img[wy:wy+7,wx:wx+9]=k*(.45+.18*i)
            if r.rand()<.22: img[top-3:top,x:x+bw]=k
            if r.rand()<.12: s=x+bw//2; img[top+20:top+20+r.randint(60,160),s:s+8]=k
            x+=bw+r.randint(4,26)
    return img+np.asarray(Image.fromarray(np.clip(img,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))).astype(np.float32)*.42
def a_grid(bg,pan,fg,ac,a2,r,dk,*a):
    hz=.60; img=w.grad([bg if dk else ac,mixc(bg,ac,.5),mixc(ac,a2 if not dk else '#ffb36b',.5)],V/hz); d=dist(.5,hz-.12); cut=(((V-(hz-.30))*26)%1)<np.clip((V-(hz-.22))*2.6,0,.75); img=w.mix(img,w.grad(['#ffe66d','#ff8a5c',ac],(V-hz+.35)/.35),w.smooth(.23,.2285,d)*(~cut))
    z=1/np.clip(V-hz,.003,1); gx=np.abs(((U-.5)*AR*z*1.1)%1-.5); gz=np.abs((z*.9)%1-.5); ln=np.maximum(np.exp(-((.5-gx)/(.0022*z+.012))**2),np.exp(-((.5-gz)/(.012*z**.9+.012))**2))*np.exp(-(z/42)**2)
    fl0=w.mix(w.grad([mixc(bg,ac,.35),bg if dk else mixc(a2,bg,.5)],(V-hz)/(1-hz)),fl(a2),np.clip(ln,0,1)*.9); return w.mix(img,fl0,(V>hz)*1.0)+hx(a2)*(np.exp(-((V-hz)/.004)**2)*.8)[...,None]
def a_neon(bg,pan,fg,ac,a2,r,dk,deep,*a):
    img=w.grad([deep,bg,mixc(bg,ac,.16)],U*.6+V*.4)
    for i in range(7): s=(.35+r.rand()*.5)*(1 if i%2 else -1); q=r.rand()*1.2; d=np.abs((V-.5)-s*(U-q)+.06*np.sin(U*8+i)); img=img+hx([ac,a2][i%2])*((np.exp(-(d/.0022)**2)*.95+np.exp(-d/.028)*.34)*(.35+.65*w.smooth(0,.5,np.abs(U-q))))[...,None]
    return img
def cloud(sd,n):  # soft nebula: rounded noise at four sizes
    f=np.zeros((H,W),np.float32); q=np.random.RandomState(sd)
    for o in range(5): m=n*2**o; im=Image.fromarray((q.rand(m,int(m*AR))*255).astype(np.uint8)).resize((W//2,H//2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(H/2/m*.42)); f+=np.asarray(im.resize((W,H),Image.BICUBIC)).astype(np.float32)/255/2**(o*.85)
    return (f-f.min())/(f.max()-f.min())
def a_stars(bg,pan,fg,ac,a2,r,dk,deep,lit,sd):
    f=cloud(sd,3); g=cloud(sd+3,3); img=w.grad([deep,bg],V)+hx(ac)*(w.smooth(.42,1,f)*.85)[...,None]+hx(a2)*(w.smooth(.5,.95,g)*w.smooth(.4,.8,f)*.7)[...,None]
    for _ in range(1700): x,y,s=r.randint(1,W-3),r.randint(1,H-3),1+(r.rand()<.10); img[y:y+s+1,x:x+s+1]+=r.randint(40,215)
    return img
# ---- drawn with shapes on a soft gradient
def over(base,f):
    im=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); f(ImageDraw.Draw(ov)); return np.asarray(Image.alpha_composite(im,ov).convert('RGB')).astype(np.float32)
def a_snow(bg,pan,fg,ac,a2,r,dk,*a):
    def f(d):
        for _ in range(46):
            cx,cy,R=r.randint(0,W),r.randint(0,H),r.randint(16,120); c=rgb('#ffffff' if dk or r.rand()<.4 else ac,r.randint(40,150)); t0=r.rand(); lw=max(2,R//22)
            for k in range(6):
                t=t0+k*np.pi/3; d.line([(cx,cy),(cx+R*np.cos(t),cy+R*np.sin(t))],fill=c,width=lw)
                for s in(.45,.7):
                    x,y=cx+R*s*np.cos(t),cy+R*s*np.sin(t)
                    for o in(-1,1): d.line([(x,y),(x+R*.24*np.cos(t+o*1.05),y+R*.24*np.sin(t+o*1.05))],fill=c,width=lw)
    return over(w.grad([mixc(ac,bg,.55),bg,mixc(bg,ac,.25) if dk else mixc(bg,'#ffffff',.5)],V),f)
def a_blossom(bg,pan,fg,ac,a2,r,*a):
    tips=[]
    def f(d):
        def branch(x,y,t,l,wd):
            if wd<3: return
            e=(x+l*np.cos(t),y+l*np.sin(t)); d.line([(x,y),e],fill=rgb(mixc(fg,'#8a5a4a',.4)),width=int(wd)); tips.append(e); branch(*e,t+.15+.35*r.rand(),l*.82,wd*.72); branch(*e,t-.2-.35*r.rand(),l*.78,wd*.66)
        branch(W+20,H*.10,2.86,420,30); branch(-20,H*.95,-.30,300,20)
        for _ in range(1300):
            if r.rand()<.80: x,y=tips[r.randint(len(tips))]; x+=r.normal(0,46); y+=r.normal(0,40); R=r.randint(8,17)
            else: x,y,R=r.randint(0,W),r.randint(0,H),r.randint(4,9)
            c=rgb(mixc([ac,a2,'#ffffff'][r.randint(3)],'#ffffff',.35),225); t0=r.rand()*6
            for k in range(5): px,py=x+R*.75*np.cos(t0+k*1.257),y+R*.75*np.sin(t0+k*1.257); d.ellipse([px-R*.62,py-R*.62,px+R*.62,py+R*.62],fill=c)
            d.ellipse([x-R*.22,y-R*.22,x+R*.22,y+R*.22],fill=rgb(ac,230))
    return over(w.grad(['#ffffff',bg,mixc(a2,bg,.45)],V*.7+U*.3),f)
def a_fruit(bg,pan,fg,ac,a2,r,*a):
    def f(d):
        for i in range(15):
            cx,cy,R=int((i%5+.5+(r.rand()-.5)*.5)*W/5),int((i//5+.5+(r.rand()-.5)*.5)*H/3),r.randint(70,130); pts=[]
            for t in np.linspace(0,2*np.pi,60): s=np.sin(t); pts.append((cx+R*.86*np.cos(t)*(1-.39*max(s,0)**1.5),cy+R*(1.12*s if s>0 else .72*s)))
            d.polygon(pts,fill=rgb(ac)); d.polygon([(cx+(x-cx)*.5-R*.25,cy+(y-cy)*.42-R*.14) for x,y in pts],fill=rgb(mixc(ac,'#ffffff',.14)))
            for k in range(24): t=r.rand()*6.28; q=r.rand()**.5*.74; x,y=cx+R*.74*q*np.cos(t),cy+R*.10+R*.72*q*np.sin(t); d.ellipse([x-3,y-5,x+3,y+5],fill=rgb('#ffe08a'))
            for k in range(7): t=-np.pi/2+(k-3)*.46; d.polygon([(cx-R*.12,cy-R*.62),(cx+R*.56*np.cos(t),cy-R*.52+R*.36*np.sin(t)),(cx+R*.12,cy-R*.62)],fill=rgb(mixc(a2,'#000000',.05*(k%3))))
    return over(w.grad([mixc(bg,'#ffffff',.3),bg,mixc(ac,bg,.78)],V),f)
def a_rain(bg,pan,fg,ac,a2,r,*a):
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',26); ch='0123456789ABCDEFGHJKLMNPRSTUVXYZ:.=*+-<>'
    def f(d):
        for x in range(0,W,24):
            y0,L,k0=r.randint(-H,H),r.randint(12,44),.35+.65*r.rand()
            for k in range(L): d.text((x,y0+k*28),ch[r.randint(len(ch))],font=font,fill=rgb('#d8ffe2' if k==L-1 else ac,int(210*k0*(k/L)**1.4)+8))
    return over(w.grad([bg,mixc(bg,ac,.10)],V),f)
def a_cubes(bg,pan,fg,ac,a2,r,dk,deep,*a):
    def f(d):
        s=88
        for j in range(-1,int(H/(s*1.5))+2):
            for i in range(-1,int(W/(s*1.732))+2):
                cx,cy=(i+(j%2)/2)*s*1.732,j*s*1.5; q=[(cx+s*np.cos(np.pi/6+k*np.pi/3),cy+s*np.sin(np.pi/6+k*np.pi/3)) for k in range(6)]; t=float(np.clip(r.rand()**2.2*(cx/W*.7+.3),0,1))
                for c,ix in((mixc(pan,ac,t),(3,4,5)),(mixc(bg,ac,t*.75),(5,0,1)),(mixc(deep,ac,t*.55),(1,2,3))): d.polygon([(cx,cy)]+[q[k] for k in ix],fill=rgb(c))
    return over(w.grad([deep,bg],V),f)
def a_spheres(bg,pan,fg,ac,a2,r,dk,deep,lit,sd):
    def f(d):
        for i in range(26):
            R,cx,cy=r.randint(40,210),r.randint(0,W),r.randint(int(H*.25),H); c=[ac,a2,pan,lit][i%4]
            for k in range(30): t=k/29; q,o=R*(1-t),R*.36*t; d.ellipse([cx-q-o,cy-q-o,cx+q-o,cy+q-o],fill=rgb(mixc(mixc(c,'#000000',.62),mixc(c,'#ffffff',.72),t**1.25)))
    return over(w.grad([mixc(bg,'#000000',.45),bg,mixc(bg,a2,.4)],V),f)
def a_paper(bg,pan,fg,ac,a2,r,*a):
    def f(d):
        for y in range(210,H,64): d.line([(0,y),(W,y)],fill=rgb(a2,80),width=2)
        d.line([(300,0),(300,H)],fill=(200,70,60,90),width=3); P=[(700+t*1250+90*np.cos(t*34),H*.55+120*np.sin(t*34)*(1-t*.6)+40*np.sin(t*9)) for t in np.linspace(0,1,900)]
        for k in range(len(P)-1): d.line([P[k],P[k+1]],fill=rgb(fg,235),width=int(5+4*abs(np.sin(k*.11))))
    return over(w.grad([bg,mixc(bg,a2,.18)],V),f)
def buttons(id,fam,lay,p):
    bg,pan,fg,ac,a2=p; B=lambda fill,g,c,**k:dict(fill=fill,glyph=g,gcol=c,**k); on=lambda c:'#ffffff' if lum(c)<150 else '#111111'; soft,hot=mixc(pan,fg,.16),mixc(pan,fg,.32)
    # three families of buttons, so neighbours do not all look alike
    if fam==OLD: k=dict(shape='square',rim=fg,lw=5); setof(id,B(ac if id=='haiku' else pan,'x',fg,sz=12,**k),B(pan,'_',fg,sz=14,**k),B(pan,'o',fg,sz=13,**k),hover=dict(close=B(ac,'x',on(ac),sz=12,**k),minimize=B(soft,'_',fg,sz=14,**k),maximize=B(soft,'o',fg,sz=13,**k)))
    elif lay in('dock','tiling'): c3=hot if abs(lum(ac)-lum(a2))<20 else mixc(ac,a2,.5); setof(id,B(ac,'',None),B(a2,'',None),B(c3,'',None),hover=dict(close=B(ac,'x',on(ac),sz=12),minimize=B(a2,'-',on(a2),sz=13),maximize=B(c3,'+',on(c3),sz=13)))
    else: k=dict(sz=11,lw=5); c4=mixc(ac,'#ffffff',.25); setof(id,B(ac,'x',on(ac),**k),B(soft,'_',fg,**k),B(soft,'o',fg,**k),hover=dict(close=B(c4,'x',on(c4),**k),minimize=B(hot,'_',fg,**k),maximize=B(hot,'o',fg,**k)))
def mark(id,p):  # our own mark in the look's two colours; assets.py puts the project's own logo here where Simple Icons has one
    bg,pan,fg,ac,a2=p; im=canvas(128); d=ImageDraw.Draw(im); m=ac if abs(lum(ac)-lum(pan))>45 else fg; s=a2 if abs(lum(a2)-lum(pan))>45 else mixc(m,fg,.5); d.pieslice([14*Q,14*Q,114*Q,114*Q],90,360,fill=m); d.ellipse([70*Q,70*Q,112*Q,112*Q],fill=s); done(im,f'{A}/logo/{id}.png')
if __name__=='__main__':
    for id,name,fam,year,desc,p,lay,lau,(kind,seed),icons,font in ROWS:
        if not sys.argv[1:] or id in sys.argv[1:]: art(kind,id,p,seed); buttons(id,fam,lay,p); mark(id,p)
    print(len(ROWS),'looks')
