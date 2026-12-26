"""Logos, folder icon packs, dock icons and window buttons. Usage: python build/assets.py <folder with svg/, papirus/, whitesur/>"""
import os,sys,json,struct,ctypes,io,shutil,subprocess
from ctypes import wintypes as w
from PIL import Image,ImageDraw,ImageFilter
S=os.path.abspath(sys.argv[1]); R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); A=R+'/engine/assets'; T=R+'/build/tmp'
for d in('logo','icons','apps','buttons'): shutil.rmtree(f'{A}/{d}',ignore_errors=True)      # generated only by this script
os.makedirs(T,exist_ok=True); jobs=[]
def job(src,dst,size=256,color=None): jobs.append(dict(src=src,dst=dst,size=size,color=color))
# ---------------------------------------------------------------- logos (Simple Icons, CC0)
L=dict(apple=('apple','#1d1d1f'),applew=('apple','#ffffff'),ubuntu=('ubuntu','#ffffff'),mint=('linuxmint','#86be43'),kde=('kde','#3daee9'),fedora=('fedora','#ffffff'),elementary=('elementary','#ffffff'),kali=('kalilinux','#367bf0'),debian=('debian','#d70a53'),arch=('archlinux','#1793d1'),zorin=('zorin','#15a6f0'),pop=('popos','#48b9c7'),deepin=('deepin','#0f7bff'),manjaro=('manjaro','#35bf5c'),steam=('steam','#c7d5e0'),chrome=('googlechrome','#4285f4'))
for k,(n,c) in L.items(): job(f'{S}/svg/node_modules/simple-icons/icons/{n}.svg',f'{A}/logo/{k}.png',128,c)
# ---------------------------------------------------------------- folder packs
PP=S+'/papirus/Papirus/64x64'; WS=S+'/whitesur/src'
def papirus(c): return dict(folder=f'{PP}/places/folder-{c}.svg',open=f'{PP}/places/folder-{c}-open.svg',documents=f'{PP}/places/folder-{c}-documents.svg',downloads=f'{PP}/places/folder-{c}-download.svg',music=f'{PP}/places/folder-{c}-music.svg',pictures=f'{PP}/places/folder-{c}-pictures.svg',videos=f'{PP}/places/folder-{c}-video.svg',desktop=f'{PP}/places/user-{c}-desktop.svg',home=f'{PP}/places/user-{c}-home.svg',network=f'{PP}/places/folder-{c}-network.svg',trash=f'{PP}/places/user-trash.svg',trashfull=f'{PP}/places/user-trash-full.svg',pc=f'{PP}/devices/computer.svg',disk=f'{PP}/devices/drive-harddisk.svg',cd=f'{PP}/devices/drive-optical.svg',usb=f'{PP}/devices/drive-removable-media.svg')
def white(): p=WS+'/places/scalable'; d=WS+'/devices/scalable'; return dict(folder=f'{p}/folder.svg',open=f'{p}/folder-open.svg',documents=f'{p}/folder-documents.svg',downloads=f'{p}/folder-download.svg',music=f'{p}/folder-music.svg',pictures=f'{p}/folder-images.svg',videos=f'{p}/folder-videos.svg',desktop=f'{p}/user-desktop.svg',home=f'{p}/user-home.svg',network=f'{p}/folder-public.svg',trash=f'{p}/user-trash.svg',trashfull=f'{p}/user-trash-full.svg',pc=f'{d}/computer.svg',disk=f'{d}/drive-harddisk.svg',cd=f'{d}/drive-optical.svg',usb=f'{d}/drive-removable-media-usb.svg')
PACKS=dict(mac=white(),**{c:papirus(c) for c in('yaru','adwaita','breeze','green','cyan','blue','indigo','violet','teal','darkcyan','deeporange')})
for n,p in PACKS.items():
    for k,f in p.items(): job(f,f'{T}/{n}/{k}.png')
# ---------------------------------------------------------------- dock icons
AP=PP+'/apps'; WA=S+'/whitesur'
def dock(n,d):
    for k,f in d.items(): job(f,f'{A}/apps/{n}/{k}.png',192)
def wfind(*n):
    for x in n:
        for q in('src','links'):
            f=f'{WA}/{q}/apps/scalable/{x}.svg'
            if os.path.lexists(f):
                for _ in range(5):
                    if not os.path.islink(f): break
                    f=f'{WA}/src/apps/scalable/'+os.path.basename(os.readlink(f)) if os.path.exists(f'{WA}/src/apps/scalable/'+os.path.basename(os.readlink(f))) else f'{WA}/links/apps/scalable/'+os.path.basename(os.readlink(f))
                if os.path.exists(f): return f
dock('mac',dict(files=wfind('file-manager'),settings=wfind('preferences-system'),store=wfind('appstore','software-store'),terminal=wfind('terminal'),calc=wfind('calculator'),notes=wfind('accessories-text-editor'),trash=WS+'/places/scalable/user-trash.svg',apps=wfind('launchpad','lauchpad','deepin-launcher','app-launcher') or f'{AP}/deepin-launcher.svg'))
for n,(f,s,st) in dict(gnome=('org.gnome.Nautilus','gnome-control-center','org.gnome.Software'),kde=('org.kde.dolphin','systemsettings','plasmadiscover'),mint=('nemo','preferences-system','mintinstall')).items():
    dock(n,dict(files=f'{AP}/{f}.svg',settings=f'{AP}/{s}.svg',store=f'{AP}/{st}.svg',terminal=f'{AP}/utilities-terminal.svg',calc=f'{AP}/accessories-calculator.svg',notes=f'{AP}/accessories-text-editor.svg',trash=f'{PP}/places/user-trash.svg'))
json.dump(jobs,open(T+'/jobs.json','w')); subprocess.run(['node',R+'/build/svg.js',T+'/jobs.json'],check=True,env={**os.environ,'SVGMOD':S+'/svg'})
# ---------------------------------------------------------------- our own drawings
from draw import *
def panes(col,skew,gap): # four-pane window mark; skew=0 gives the flat Windows 11 one
    im=canvas(128); d=ImageDraw.Draw(im); a,b=14*Q,114*Q; m=64*Q; g=gap*Q/2; s=skew*Q
    f=lambda x,y:(x,y+(s*(b-x)/(b-a))*(1 if y<m else -1))
    for x0,x1 in((a,m-g),(m+g,b)):
        for y0,y1 in((a,m-g),(m+g,b)): d.polygon([f(x0,y0),f(x1,y0),f(x1,y1),f(x0,y1)] if skew else [(x0,y0),(x1,y0),(x1,y1),(x0,y1)],fill=col)
    return im
done(panes('#0078d4',0,8),A+'/logo/win11.png'); done(panes('#ffffff',12,7),A+'/logo/win10.png'); done(panes('#ffffff',12,7),A+'/logo/win81.png')
def orb(f,base,edge,quad=('#f25022','#7fba00','#00a4ef','#ffb900'),k=0):
    im=canvas(108); d=ImageDraw.Draw(im); c=54*Q
    for r in range(50*Q,0,-Q): t=r/(50*Q); d.ellipse([c-r,c-r,c+r,c+r],fill=tuple(int(base[i]*(1-t)*(1.35+k)+edge[i]*t) if base[i]*(1-t)*(1.35+k)+edge[i]*t<255 else 255 for i in range(3))+(255,))
    q=[(30,35,51,32),(56,31,77,30),(30,58,51,56),(56,55,77,55)]
    for (x0,y0,x1,y1),col in zip(q,quad): d.polygon([(x0*Q,y0*Q),((x0+x1)/2*Q,(y0-4)*Q),(x1*Q,y1*Q),(x1*Q,(y1+20)*Q),((x0+x1)/2*Q,(y0+16)*Q),(x0*Q,(y0+20)*Q)],fill=col)
    g=canvas(108); e=ImageDraw.Draw(g); e.ellipse([14*Q,7*Q,94*Q,56*Q],fill=(255,255,255,92)); im=Image.alpha_composite(im,g); d=ImageDraw.Draw(im); d.ellipse([4*Q,4*Q,104*Q,104*Q],outline=(255,255,255,120),width=2*Q); return im
def strip(f,*im): # Open-Shell button: normal, hot, pressed one under another
    s=Image.new('RGBA',(108,324)); [s.paste(i.resize((108,108),Image.LANCZOS),(0,108*n)) for n,i in enumerate(im)]; s.save(f)
strip(A+'/logo/orb7.png',orb('',(60,140,210),(8,34,70)),orb('',(110,190,245),(16,64,120),k=.3),orb('',(40,100,160),(4,20,46)))
strip(A+'/logo/orbvista.png',orb('',(50,80,96),(6,14,20)),orb('',(90,150,170),(14,40,52),k=.3),orb('',(30,50,60),(3,8,12)))
B=lambda fill,g,c,**k:dict(fill=fill,glyph=g,gcol=c,**k)
setof('aero',B('#c9462c','x','#ffffff',shape='round',rim='#7d2417'),B('#8fb0d0','_','#ffffff',shape='round',rim='#4d6f92'),B('#8fb0d0','o','#ffffff',shape='round',rim='#4d6f92'),hover=dict(close=B('#f06a44','x','#ffffff',shape='round',rim='#ffd0b8'),minimize=B('#5fb4ee','_','#ffffff',shape='round',rim='#d8f1ff'),maximize=B('#5fb4ee','o','#ffffff',shape='round',rim='#d8f1ff')))
setof('aqua',B('#e8453c','','#5a0f0a',rim='#8f2a22',gloss=True),B('#f2b430','','#6b4a05',rim='#a3761a',gloss=True),B('#63c33f','','#1f4d10',rim='#3f8426',gloss=True),hover=dict(close=B('#e8453c','x','#5a0f0a',rim='#8f2a22',gloss=True,sz=11),minimize=B('#f2b430','-','#6b4a05',rim='#a3761a',gloss=True,sz=13),maximize=B('#63c33f','+','#1f4d10',rim='#3f8426',gloss=True,sz=13)))
setof('platinum',B('#dddddd','','#333333',shape='square',rim='#5a5a5a'),B('#dddddd','-','#5a5a5a',shape='square',rim='#5a5a5a',sz=26),B('#dddddd','o','#5a5a5a',shape='square',rim='#5a5a5a',sz=14,lw=4))
def gn(n,bg,fg,cbg,cfg,hot,chot): setof(n,B(cbg,'x',cfg,sz=11,lw=5),B(bg,'_',fg,sz=11,lw=5),B(bg,'o',fg,sz=11,lw=5),hover=dict(close=B(chot,'x','#ffffff',sz=11,lw=5),minimize=B(hot,'_',fg,sz=11,lw=5),maximize=B(hot,'o',fg,sz=11,lw=5)))
gn('yaru','#4a4a4a','#ffffff','#e95420','#ffffff','#666666','#ff6f3c'); gn('gnome','#464646','#ffffff','#464646','#ffffff','#606060','#707070'); gn('gnomelight','#dcdcdc','#2e2e2e','#dcdcdc','#2e2e2e','#c6c6c6','#b8b8b8'); gn('mint','#5a5a5a','#ffffff','#8ab84a','#ffffff','#747474','#a4d45e'); gn('pop','#574f4a','#ffffff','#faa41a','#2b2520','#6f665f','#ffbe52'); gn('kali','#2b3a55','#ffffff','#367bf0','#ffffff','#3c4f73','#5d97ff'); gn('arch','#24384c','#ffffff','#1793d1','#ffffff','#35506b','#4fb8ea'); gn('manjaro','#2a4a42','#ffffff','#35bf5c','#ffffff','#3a6359','#5ad97e')
def br(n,fg): setof(n,B(None,'x',fg,sz=15,lw=5),B(None,'v',fg,sz=17,lw=5),B(None,'^',fg,sz=17,lw=5),B(None,'d',fg,sz=17,lw=5),hover=dict(close=B('#da4453','x','#ffffff',sz=13,lw=5),minimize=B(fg,'v','#eff0f1' if fg!='#fcfcfc' else '#31363b',sz=14,lw=5),maximize=B(fg,'^','#eff0f1' if fg!='#fcfcfc' else '#31363b',sz=14,lw=5)))
br('breeze','#31363b'); br('breezedark','#fcfcfc')
# ---------------------------------------------------------------- resource-only dlls the icon redirect mod reads
def stub():
    coff=struct.pack('<HHIIIHH',0x8664,1,0,0,0,240,0x2022); opt=struct.pack('<HBBIIIII',0x20b,14,0,0,512,0,0,0x1000)+struct.pack('<QII',0x180000000,0x1000,0x200)+struct.pack('<HHHHHHIIIIHH',6,0,0,0,6,0,0,0x2000,0x200,0,2,0x100)+struct.pack('<QQQQII',0x100000,0x1000,0x100000,0x1000,0,16)
    dd=[(0,0)]*16; dd[2]=(0x1000,16); opt+=b''.join(struct.pack('<II',*x) for x in dd); s=b'.rsrc\0\0\0'+struct.pack('<IIIIIIHHI',16,0x1000,512,512,0,0,0,0,0x40000040)
    return (b'MZ'+b'\0'*58+struct.pack('<I',64)+b'PE\0\0'+coff+opt+s).ljust(512,b'\0')+b'\0'*512
k=ctypes.WinDLL('kernel32',use_last_error=True); k.BeginUpdateResourceW.restype=w.HANDLE; k.UpdateResourceW.argtypes=[w.HANDLE,ctypes.c_void_p,ctypes.c_void_p,w.WORD,ctypes.c_char_p,w.DWORD]; k.EndUpdateResourceW.argtypes=[w.HANDLE,w.BOOL]
SZ=(256,64,48,40,32,24,20,16)
def entry(im,s):
    im=im.resize((s,s),Image.LANCZOS)
    if s==256: o=io.BytesIO(); im.save(o,'PNG'); return o.getvalue()
    px=im.transpose(Image.FLIP_TOP_BOTTOM).tobytes('raw','BGRA'); st=((s+31)//32)*4; return struct.pack('<IiiHHIIiiII',40,s,s*2,1,32,0,len(px)+st*s,0,0,0,0)+px+b'\0'*(st*s)
def dll(dst,m,pack):
    open(dst,'wb').write(stub()); h=k.BeginUpdateResourceW(dst,True); assert h; n=0; seen={}
    for gid,name in sorted(m.items()):
        if name not in seen:
            im=Image.open(f'{T}/{pack}/{name}.png').convert('RGBA'); seen[name]=[]
            for s in SZ: n+=1; d=entry(im,s); assert k.UpdateResourceW(h,3,n,1033,d,len(d)); seen[name].append((s,len(d),n))
        o=struct.pack('<HHH',0,1,len(SZ))+b''.join(struct.pack('<BBBBHHIH',s&255,s&255,0,0,1,32,l,i) for s,l,i in seen[name]); assert k.UpdateResourceW(h,14,gid,1033,o,len(o))
    assert k.EndUpdateResourceW(h,False)
I={3:'folder',4:'folder',5:'open',6:'open',162:'folder',166:'folder',174:'folder',175:'folder',54:'trashfull',55:'trash',109:'pc',30:'cd',32:'disk',35:'usb',36:'disk',110:'desktop',183:'desktop',112:'documents',1002:'documents',184:'downloads',108:'music',113:'pictures',189:'videos',123:'home',25:'network',1303:'folder'}
H={4:'folder',5:'open',32:'trash',33:'trashfull',16:'pc',9:'disk',8:'usb',12:'cd',35:'desktop',18:'network',235:'documents',236:'pictures',237:'music',238:'videos'}
for n,p in PACKS.items():
    have={x for x in p if os.path.exists(f'{T}/{n}/{x}.png')}; miss=set(p)-have
    if miss: print(n,'missing',miss)
    d=f'{A}/icons/{n}'; os.makedirs(d,exist_ok=True); dll(d+'/imageres.dll',{a:b for a,b in I.items() if b in have},n); dll(d+'/shell32.dll',{a:b for a,b in H.items() if b in have},n)
    open(d+'/theme.ini','w',newline='\r\n').write('[redirections]\n'+''.join(f'%SystemRoot%\\{q}\\{x}.dll{e}={x}.dll\n' for x in('imageres','shell32') for q,e in(('System32',''),('SystemResources','.mun'))))
print('assets ok',sum(len(f) for _,_,f in os.walk(A)))
