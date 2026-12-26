"""Reads every mod's header and default settings once, so the engine never parses YAML on the user's machine."""
import re,json,glob,os,yaml,hashlib
R=os.path.join(os.path.dirname(__file__),'..','engine'); out={}
def flat(items,prefix,o):
    for it in items:
        k=next(x for x in it if not x.startswith('$')); val(it[k],prefix+k,o)
def isgroup(v): return isinstance(v,list) and v and all(isinstance(x,dict) and any(not str(k).startswith('$') for k in x) for x in v)
def val(v,name,o):
    if isgroup(v): flat(v,name+'.',o)
    elif isinstance(v,list):
        for i,x in enumerate(v): val(x,'%s[%d]'%(name,i),o)
    elif isinstance(v,bool): o[name]=int(v)
    else: o[name]='' if v is None else v
for f in sorted(glob.glob(R+'/mods/*.wh.cpp')):
    s=open(f,encoding='utf-8-sig').read(); id=os.path.basename(f)[:-7]
    h={'include':[],'exclude':[],'architecture':[]}
    for k,v in re.findall(r'(?m)^//\s*@(\S+)[ \t]+(.*?)\s*$',s.split('==/WindhawkMod==')[0]):
        if k in h and isinstance(h[k],list): h[k].append(v)
        else: h[k]=v
    m=re.search(r'==WindhawkModSettings==\s*/\*(.*?)\*/',s,re.S); o={}
    if m:
        class L(yaml.SafeLoader): pass
        L.yaml_implicit_resolvers={k:[(t,r) for t,r in v if t in('tag:yaml.org,2002:int','tag:yaml.org,2002:null')] for k,v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
        L.add_implicit_resolver('tag:yaml.org,2002:bool',re.compile('^(?:true|false)$'),list('tf'))
        flat(yaml.load(m.group(1),L) or [],'',o)
    out[id]=dict(version=h.get('version','1.0'),include=h['include'],exclude=h['exclude'],arch=h['architecture'],opts=h.get('compilerOptions','').split(),hash=hashlib.sha1(s.encode()).hexdigest()[:8],settings=o)
    print(id,h.get('version'),h['include'][:3],len(o))
json.dump(out,open(R+'/mods/mods.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
