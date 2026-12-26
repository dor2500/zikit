"""Puts the projects' own marks (Simple Icons, CC0) on the looks in more.py that have one. python build/morelogos.py <folder with node_modules/simple-icons and @resvg/resvg-js>"""
import json,os,subprocess,sys
from more import ROWS,lum
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); S=os.path.abspath(sys.argv[1]); T=R+'/build/tmp'; os.makedirs(T,exist_ok=True)
N=dict(opensuse='opensuse',endeavour='endeavouros',mx='mxlinux',solus='solus',tails='tails',rocky='rockylinux',alma='almalinux',redhat='redhat',centos='centos',nixos='nixos',gentoo='gentoo',void='voidlinux',alpine='alpinelinux',slackware='slackware',kubuntu='kubuntu',xubuntu='xubuntu',lubuntu='lubuntu',mate='ubuntumate',raspberry='raspberrypi',parrot='parrotsecurity',qubes='qubesos',freebsd='freebsd')
P={r[0]:r[5] for r in ROWS}; ink=lambda p:p[3] if abs(lum(p[3])-lum(p[1]))>45 else p[2]
json.dump([dict(src=f'{S}/node_modules/simple-icons/icons/{n}.svg',dst=f'{R}/engine/assets/logo/{k}.png',size=128,color=ink(P[k])) for k,n in N.items()],open(T+'/logos.json','w')); subprocess.run(['node',R+'/build/svg.js',T+'/logos.json'],check=True,env={**os.environ,'SVGMOD':S})
