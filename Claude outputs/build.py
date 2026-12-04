import csv, collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from norm import norm
D=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
VAR={'教':'敎','从':'從','学':'學'}
hun=collections.defaultdict(list); words=collections.defaultdict(list)
for line in open(D+'/lh/data/hanja/hanja.txt',encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    p=line.rstrip('\n').split(':',2)
    if len(p)<3: continue
    r,h,m=p
    if len(h)==1:
        if m and m not in hun[h]: hun[h].append(m)
    elif 2<=len(h)<=4:
        words[h].append(r)
fh={}
for l in open(D+'/lh/data/hanja/freq-hanja.txt',encoding='utf-8'):
    if ':' in l and not l.startswith('#'):
        a,b=l.strip().rsplit(':',1)
        try: fh[a]=int(b)
        except: pass
fw={}
for l in open(D+'/lh/data/hanja/freq-hanjaeo.txt',encoding='utf-8'):
    if ':' in l and not l.startswith('#'):
        a,b=l.strip().rsplit(':',1)
        try: fw[a]=int(b)
        except: pass
bychar=collections.defaultdict(list)
for w,s in sorted(fw.items(), key=lambda x:-x[1]):
    if w in words and len(w)<=3:
        for c in set(w): 
            if len(bychar[c])<5: bychar[c].append([w,words[w][0]])
rows=list(csv.DictReader(open(D+'/hg/glyphs.csv',encoding='utf-8-sig')))
from opencc import OpenCC
cc=OpenCC('s2t')
MAN=dict(zip('既為啟敘兔卤吕宫内户册寝寳歳絕緑聴朙灮曐朢秌','旣爲啓敍兎鹵呂宮內戶冊寢寶歲絶綠聽明光星望秋'))
def K(c):
    for x in (c, MAN.get(c), cc.convert(c)):
        if x and len(x)==1 and (hun.get(x) or hun.get(VAR.get(x,''))): return x
    return c
g=collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r['layer'] in('oracle-bone','bronze','seal','clerical'):
        g[K(r['modern_char'])][r['layer']].append(r)
SRC={'zdic-jiaguwen':0,'xxt-jiaguwen':1}
def G(r,sc=None):
    try:
        t=open(f"{D}/hg/glyphs/{r['layer']}/{r['path']}",encoding='utf-8').read()
        n=norm(t,sc)
    except Exception as e: return None
    if not sc and (len(n['d'])>9000 or len(n['d'])<20): return None
    f=(1 if n['e'] else 0)|(2 if n['s'] else 0)|(4 if r['source'].startswith('jgw') else 0)
    return [n['v'],n['d'],f]
def pick(lst,k,key=None):
    out=[]
    for r in sorted(lst,key=key or (lambda r:0)):
        x=G(r)
        if x: out.append(x)
        if len(out)>=k: break
    return out
idx=[]; data={}; thumbs={}
def hd(h):
    seen=[]
    for m in ', '.join(h).split(', '):
        if m and m not in seen: seen.append(m)
    return ', '.join(seen[:4])
for c,L in g.items():
    if 'oracle-bone' not in L: continue
    h=hun.get(c) or hun.get(VAR.get(c,''))
    if not h: continue
    o=pick(L['oracle-bone'],4,lambda r:SRC.get(r['source'],5))
    if not o: continue
    e={'o':o}
    for lay,k in(('bronze','b'),('seal','z'),('clerical','l')):
        x=pick(L[lay],1)
        if x: e[k]=x[0]
    w=bychar.get(c) or bychar.get(VAR.get(c,''),[])
    if w: e['w']=w
    data[c]=e
    for r in sorted(L['oracle-bone'],key=lambda r:SRC.get(r['source'],5)):
        if G(r):
            t=G(r,64); thumbs[c]=[t[0],t[1],t[2]]; break
    idx.append([c,hd(h),fh.get(c,fh.get(VAR.get(c,''),0))])
idx.sort(key=lambda x:-x[2])
NS=24
sh=[{} for _ in range(NS)]
for c in data: sh[ord(c)%NS][c]=data[c]
for i,s in enumerate(sh):
    json.dump(s,open(f'{OUT}/g{i:02d}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
json.dump(idx,open(f'{OUT}/index.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(idx))

json.dump(thumbs,open(f'{OUT}/thumbs.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
sys.path.insert(0,os.path.dirname(__file__))
from core_src import U
hm={x[0]:x[1] for x in idx}
units=[]; cd={}
for uid,name,blurb,L in U:
    cs=[]
    for c,ty,st,alt,parts in L:
        if c not in data: print('MISSING',c); continue
        cs.append(c); cd[c]=dict(data[c],t=ty,s=st,a=alt,p=parts,u=uid)
    units.append([uid,name,blurb,cs])
json.dump({'units':units,'chars':cd,'x':{'吉':data['吉']}},open(f'{OUT}/core.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
