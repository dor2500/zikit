"""Original wallpapers in the spirit of each system. Nothing here is a vendor picture: everything is computed."""
import numpy as np,os,sys
from PIL import Image,ImageFilter,ImageDraw
W,H=2560,1440; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine','assets','wall'); os.makedirs(OUT,exist_ok=True)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); U,V=X/W,Y/H
hx=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
def grad(cs,t):
    t=np.clip(t,0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=t-i; f=f*f*(3-2*f); c=np.stack([hx(x) for x in cs]); return c[i]*(1-f[...,None])+c[i+1]*f[...,None]
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(seed,n,m):
    r=np.random.RandomState(seed).rand(n,m).astype(np.float32); return np.asarray(Image.fromarray(r).resize((W,H),Image.BICUBIC))
def glow(img,cx,cy,r,col,k=1.0,e=2.0):
    d=np.sqrt(((U-cx)*W/H)**2+(V-cy)**2)/r; return img+(hx(col))*(np.exp(-d**e)*k)[...,None]
def ridge(seed,base,amp,rough=5):
    r=np.random.RandomState(seed); x=np.linspace(0,1,W); y=np.zeros(W)
    for o in range(1,rough+1): y+=np.sin(x*np.pi*2*(o*.8+r.rand())+r.rand()*9)/o**1.25
    return (base+amp*y/2).astype(np.float32)
def save(n,img,blur=0):
    g=np.random.RandomState(1).normal(0,1.1,(H,W,1)); im=Image.fromarray(np.clip(img+g,0,255).astype(np.uint8))
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    im.save(f'{OUT}/{n}.jpg',quality=92); print(n,end=' ')

def hills(n,sky,layers,seed=3,soft=.012,sun=None):
    """flowing ridges, back to front, each with its own light edge"""
    img=grad(sky,V*1.15)
    if sun: img=glow(img,*sun)
    for i,(cs,base,amp) in enumerate(layers):
        y=ridge(seed+i*7,base,amp,3)[None,:]; d=V-y; m=smooth(0,soft,d); body=grad(cs,d*2.0+U*.35)
        body=body+(hx('#ffffff')*.35)*np.exp(-np.clip(d,0,9)*45)[...,None]; sh=np.exp(-np.clip(-d,0,9)*16)*(d<0); img=img*(1-.28*sh[...,None]); img=mix(img,body,m)
    save(n,img)
def ribbons(n,bg,cols,seed=5,width=.10,cy=.55,amp=.22,k=.75,ang=.0):
    """translucent silk bands"""
    img=grad(bg,V*.7+U*.3); r=np.random.RandomState(seed)
    for i,c in enumerate(cols):
        p=r.rand(4)*6; y=cy+(i-len(cols)/2)*.055+amp*(np.sin(U*3.1+p[0])*.6+np.sin(U*5.3+p[1])*.28)+ang*(U-.5); w=width*(1+.7*np.sin(U*3.7+p[2]))
        d=(V-y)/w; a=np.where(d<0,np.exp(-(d*6)**2),np.exp(-np.abs(d)*1.7)); img=mix(img,np.broadcast_to(hx(c),img.shape),a*k)
    save(n,img)
def petals(n,bg,cols,dark):
    """a big folded flower of light sheets"""
    img=grad(bg,V*.6+U*.4); img=glow(img,.5,.55,.75,cols[0],.35 if dark else .12); ax,ay=(U-.5)*W/H,V-.76
    for i in range(26):
        t=i/25; a=(-1.25+2.5*((i*7)%26)/25); ca,sa=np.cos(a),np.sin(a); u=ax*ca+ay*sa; v=-ax*sa*1.0+ay*ca; v=-v
        L=.62-.16*abs(a)/1.25; w=.17*np.clip(np.sin(np.clip(v/L,0,1)*np.pi),1e-4,1)**.62; m=smooth(0,.006,w-np.abs(u))*(v>0)*(v<L)
        body=grad(cols,.15+.6*v/L+.35*(u/(w+1e-3))*.5+.1*np.sin(t*9)); rim=np.exp(-np.clip(w-np.abs(u),0,1)*70); img=mix(img,body+hx('#ffffff')*(rim*.5)[...,None],m*.93)
    save(n,img)
def lowpoly(n,cs,seed=2,cell=230,k=26):
    r=np.random.RandomState(seed); pts=[]
    for j in range(-1,H//cell+2): pts.append([(i*cell+(j%2)*cell/2+r.randint(-70,70),j*cell+r.randint(-70,70)) for i in range(-1,W//cell+3)])
    base=grad(cs,U*.55+V*.45); im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    def tri(*p):
        cx=int(np.clip(sum(q[0] for q in p)/3,0,W-1)); cy=int(np.clip(sum(q[1] for q in p)/3,0,H-1)); d.polygon(p,fill=tuple(int(np.clip(v+s,0,255)) for v in base[cy,cx] for s in [0]) if False else tuple(np.clip(base[cy,cx]+r.randint(-k,k),0,255).astype(int)))
    for a,b in zip(pts,pts[1:]):
        for i in range(len(a)-1): tri(a[i],a[i+1],b[i]); tri(a[i+1],b[i],b[i+1])
    save(n,np.asarray(im).astype(np.float32),.6)
def aurora(n,bg,cols,seed=4,stars=0):
    img=grad(bg,V); r=np.random.RandomState(seed)
    for i,c in enumerate(cols):
        p=r.rand(3)*6; y=.62-.09*i+.16*np.sin(U*2.6+p[0])+.05*np.sin(U*7+p[1]); d=y-V; cur=.55+.45*np.sin(U*(26+9*i)+3*np.sin(U*9+p[2])); a=np.where(d>0,np.exp(-d*(5+i))*(.45+.55*cur),np.exp(d*42)); img=img+hx(c)*(a*.62)[...,None]
    if stars:
        for _ in range(stars): x,y=r.randint(0,W),r.randint(0,int(H*.75)); img[y:y+2,x:x+2]+=r.randint(40,190)
    save(n,img)
def rays(n,bg,cx,cy,col,k=.5,cnt=9,seed=1):
    img=grad(bg,np.sqrt(((U-cx)*W/H)**2+(V-cy)**2)); a=np.arctan2(V-cy,(U-cx)*W/H); r=np.random.RandomState(seed); s=np.zeros((H,W),np.float32)
    for i in range(cnt): s+=np.exp(-((np.angle(np.exp(1j*(a-r.rand()*6.28))))/(.05+.13*r.rand()))**2)*(.4+.6*r.rand())
    d=np.sqrt(((U-cx)*W/H)**2+(V-cy)**2); img=img+hx(col)*(s*np.exp(-d*2.0)*k)[...,None]; img=glow(img,cx,cy,.24,'#ffffff',.42); save(n,img)
def beams(n):
    """light falling through a four-pane window"""
    img=grad(['#021024','#052a5c','#0a4f9c'],1-np.sqrt(((U-.72)*1.5)**2+(V-.5)**2)); cx,cy=.70,.5
    for sx in(0,1):
        for sy in(0,1):
            x0,x1=[(cx-.085,cx-.004),(cx+.004,cx+.105)][sx]; t=(U-x0)/(x1-x0); sk=.018*(U-cx)/.1; y0,y1=[(cy-.155-sk,cy-.006),(cy+.006,cy+.155+sk)][sy]; m=smooth(0,.03,t)*smooth(1,.97,t)*smooth(y0,y0+.004,V)*smooth(y1,y1-.004,V); img=mix(img,grad(['#58c6ff','#e8fbff'],t*.6+V*.4),m)
    g=np.zeros((H,W),np.float32)
    for k in np.linspace(-.24,.24,7): yy=cy+(V-cy); s=(V-cy)/np.maximum(cx-U,.02); g+=np.exp(-((s-k*4.2)/.16)**2)*(U<cx-.085)*np.exp(-(cx-U)*2.6)
    img=img+hx('#2f9df0')*(g*.45)[...,None]; save(n,glow(img,cx,cy,.42,'#1c86e0',.5))
def stripes(n,a,b,step=4): save(n,mix(np.broadcast_to(hx(a),(H,W,3)),np.broadcast_to(hx(b),(H,W,3)),((Y//step)%2)*.5))
def tiles(n,a,b): # quiet diagonal weave
    save(n,mix(np.broadcast_to(hx(a),(H,W,3)),np.broadcast_to(hx(b),(H,W,3)),(((X+Y)//6)%2)*(((X-Y)//6)%2)*1.0))
def bubbles(n,bg,cols,seed=6,cnt=26):
    img=grad(bg,U*.5+V*.5); r=np.random.RandomState(seed)
    for i in range(cnt): cx,cy,R=r.rand(),r.rand(),.05+.22*r.rand()**2; d=np.sqrt(((U-cx)*W/H)**2+(V-cy)**2); m=smooth(R,R-.003,d); img=mix(img,np.broadcast_to(hx(cols[i%len(cols)]),img.shape),m*(.10+.22*r.rand())); img=img+hx('#ffffff')*(np.exp(-((d-R)/.0022)**2)*.13)[...,None]
    save(n,img)
def peaks(n,sky,cols,seed=8,sun=None,stars=0):
    """jagged mountain layers"""
    img=grad(sky,V*1.3); r=np.random.RandomState(seed)
    if stars:
        for _ in range(stars): x,y=r.randint(0,W),r.randint(0,H//2); img[y:y+2,x:x+2]+=r.randint(40,170)
    if sun: img=glow(img,*sun)
    for i,c in enumerate(cols):
        n0=6+i*3; kx=np.linspace(0,1,n0*4+1); ky=.50+i*.085+(r.rand(len(kx))-.62)*(.30-.03*i); y=np.interp(np.linspace(0,1,W),kx,ky)+np.interp(np.linspace(0,1,W),np.linspace(0,1,260),(r.rand(260)-.5)*.018); d=V-y[None,:].astype(np.float32); img=mix(img,grad([c,sky[-1]],np.clip(d*1.5,0,1)*.55),smooth(0,.002,d))
    save(n,img)

ALL=dict(
 longhorn=lambda:ribbons('longhorn',['#0a2a4a','#2d6ea3','#8fc1dd'],['#d9eef8','#7fb8dc','#3f86ba','#cfe6f2'],3,.12),
 vista=lambda:aurora('vista',['#03141f','#0b3b45','#1d6b5a','#06222c'],['#2fd38c','#9be15d','#19b5c9','#e8f7a0'],4),
 win7=lambda:rays('win7',['#6fc3ea','#2a86c4','#0f5596','#07305f','#041c3c'],.5,.47,'#8fd8ff',.42,11),
 win81=lambda:ribbons('win81',['#e56a1c','#d9531e','#b93a22'],['#f5a623','#f08b1d','#ffd27a','#c43e1c'],9,.22,.6,.3,.55),
 win10=lambda:beams('win10'),
 win11=lambda:petals('win11',['#cfe4f7','#b7d3ee','#dcebf9'],['#0a3fb8','#1a6cf0','#59a8ff','#b5dcff'],False),
 win11dark=lambda:petals('win11dark',['#05070f','#0a1024','#04060d'],['#1b1464','#3d2bd1','#7a4dff','#e08cff'],True),
 platinum=lambda:tiles('platinum','#6a6fa8','#7479b3'),
 aqua=lambda:ribbons('aqua',['#0b3f8f','#2f7bd0','#8cc4f0'],['#cfe8fb','#6fb1ea','#3b86d6','#a5d2f5','#1f62b8'],12,.16,.5,.26,.6),
 bigsur=lambda:hills('bigsur',['#2f6fde','#7fb2f0','#f7c9b0'],[(['#5a7be8','#8a4fd0'],.34,.14),(['#e0578f','#f07f5a'],.48,.13),(['#f6a23c','#e8483f'],.62,.12),(['#7b2fb5','#3a1c86'],.77,.10),(['#1d2f8f','#0d164f'],.90,.07)],3),
 sequoia=lambda:peaks('sequoia',['#0d1433','#2c2f63','#8a4f6d','#f0a070'],['#5a4a78','#40376a','#2a2752','#1a1a3c','#0d0f26'],8,(.68,.52,.26,'#ffb27a',.6),500),
 tahoe=lambda:hills('tahoe',['#0a4d8c','#2f93cf','#a8dcf0'],[(['#69c3e6','#2a8dc6'],.42,.10),(['#2a9fd8','#0f63ad'],.55,.13),(['#0f74c0','#0a3f86'],.68,.12),(['#0b4a94','#06234f'],.83,.10)],21),
 ubuntu=lambda:lowpoly('ubuntu',['#2c001e','#77216f','#c4413b','#e95420'],2),
 unity=lambda:ribbons('unity',['#2c001e','#5e2750','#a33b3b'],['#772953','#dd4814','#f08a4b','#aea79f'],15,.26,.55,.24,.4),
 fedora=lambda:peaks('fedora',['#0b1d4d','#1f4fa8','#51a2da','#cfe8f7'],['#7fb8df','#4f8fc9','#2c66a8','#1b417f','#0c2350'],14,(.32,.38,.2,'#ffffff',.5)),
 mint=lambda:hills('mint',['#0f2a1d','#1f5a3c','#6fbf73'],[(['#3f9a5c','#1f6b40'],.45,.11),(['#87cf3e','#3f8f3a'],.60,.12),(['#2f7a45','#123f28'],.75,.10),(['#0f3a26','#071a12'],.89,.06)],31),
 plasma=lambda:lowpoly('plasma',['#1b2a6b','#2f6fd6','#3daee9','#8fe0e8','#f7c6e0'],7,300,20),
 plasmadark=lambda:ribbons('plasmadark',['#0b0f1f','#14213d','#1b1138'],['#3daee9','#7a5cff','#1d99f3','#e64c8f'],22,.10,.55,.26,.5),
 elementary=lambda:hills('elementary',['#5b8fc9','#a9cbe8','#fbe3c4'],[(['#8fa8c8','#6f8db3'],.46,.10),(['#5f86a8','#456d92'],.58,.10),(['#4a7a6d','#2f5a50'],.71,.10),(['#2a4a40','#152a25'],.86,.07)],41,.004,(.7,.42,.22,'#fff1d0',.5)),
 pop=lambda:lowpoly('pop',['#1f3b45','#48b9c7','#574f4a','#faa41a'],11,260,22),
 zorin=lambda:petals('zorin',['#0a2a4a','#0f4f86','#0b2c52'],['#0b5fae','#15a6f0','#7fd4ff','#ffffff'],True),
 kali=lambda:lowpoly('kali',['#05070d','#0d1b33','#14305e','#0a1020'],19,210,9),
 deepin=lambda:hills('deepin',['#1a4fb8','#58b0f0','#f7e6d8'],[(['#5fc7e0','#2f86d0'],.45,.12),(['#3f7fe0','#5a3fc0'],.60,.13),(['#7a3fc8','#d0509a'],.76,.10),(['#2a1a6f','#120a3a'],.90,.06)],51),
 arch=lambda:peaks('arch',['#0a0f1a','#11263b','#1793d1'],['#14405f','#0f2f49','#0b2136','#081626','#050d18'],23,(.5,.5,.25,'#1793d1',.7),700),
 manjaro=lambda:ribbons('manjaro',['#0f1f1c','#16423a','#0c2a26'],['#35bf5c','#16a085','#7fe0a0','#1f7a5a'],27,.14,.55,.25,.5),
 steamos=lambda:bubbles('steamos',['#0b1626','#1a3a63','#2a1f55'],['#66c0f4','#2f6fb5','#8f5cff','#1b2838']),
 chromeos=lambda:petals('chromeos',['#f4f6fb','#e3ebf8','#f8f1ea'],['#4285f4','#34a853','#fbbc05','#ea4335'],False))
if __name__=='__main__':
    for n in (sys.argv[1:] or ALL): ALL[n]()
    print()
