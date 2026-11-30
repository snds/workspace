"""Walk the source SVG properly: transforms, clip chains, <use>, mask opacity. Output page-space items in paint order."""
import re,json,sys,collections
import xml.etree.ElementTree as ET  # nosemgrep -- use-defused-xml: parses one committed local SVG (ai/mk4.svg), not outside input
NS='{http://www.w3.org/2000/svg}'; XL='{http://www.w3.org/1999/xlink}href'
tree=ET.parse('ai/mk4.svg'); root=tree.getroot()
ids={e.get('id'):e for e in root.iter() if e.get('id')}
tok=re.compile(r'([MLCZHV])|(-?\d+\.?\d*(?:e-?\d+)?)')
def mat(t):
    if not t: return (1,0,0,1,0,0)
    m=re.match(r'matrix\(([^)]*)\)',t)
    if m: return tuple(float(x) for x in m.group(1).replace(',',' ').split())
    m=re.match(r'translate\(([^)]*)\)',t)
    if m:
        v=[float(x) for x in m.group(1).replace(',',' ').split()]; return (1,0,0,1,v[0],v[1] if len(v)>1 else 0)
    raise ValueError(t)
def mul(a,b): return (a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5])
def geom(e,M):
    tag=e.tag.replace(NS,'')
    if tag=='rect':
        x,y,w,h=(float(e.get(k,0)) for k in ('x','y','width','height'))
        cm=[('M',[(x,y)]),('L',[(x+w,y)]),('L',[(x+w,y+h)]),('L',[(x,y+h)]),('Z',[])]
    else:
        cm=[];cur=None;n=[]
        for c,v in tok.findall(e.get('d','')):
            if c:
                if cur: cm.append((cur,n))
                cur=c;n=[]
            else: n.append(float(v))
        if cur: cm.append((cur,n))
        cm=[(c,[(n[i],n[i+1]) for i in range(0,len(n)-1,2)]) for c,n in cm]
    return [(c,[(M[0]*x+M[2]*y+M[4],M[1]*x+M[3]*y+M[5]) for x,y in q]) for c,q in cm]
def bbox(cm):
    xs=[x for c,q in cm for x,y in q]; ys=[y for c,q in cm for x,y in q]
    return (min(xs),min(ys),max(xs),max(ys)) if xs else None
def isrect(cm):
    pts=[p for c,q in cm if c in 'ML' for p in q]
    if any(c=='C' for c,q in cm) or not pts: return False
    xs=sorted(set(round(p[0],1) for p in pts)); ys=sorted(set(round(p[1],1) for p in pts))
    return len(xs)<=2 and len(ys)<=2
def rgb(v):
    m=re.match(r'rgb\(([\d.]+)%,\s*([\d.]+)%,\s*([\d.]+)%\)',v or '')
    return [round(float(x)*2.55) for x in m.groups()] if m else None
grad={}
for g in root.iter():
    if g.tag in (NS+'linearGradient',NS+'radialGradient'):
        cs=[rgb(s.get('stop-color')) for s in g if s.get('stop-color')]; cs=[c for c in cs if c]
        if cs: grad[g.get('id')]=[sum(c[i] for c in cs)//len(cs) for i in range(3)]
maskop={}
for m in root.iter(NS+'mask'):
    r=[e for e in m.iter(NS+'rect')]
    maskop[m.get('id')]=float(r[0].get('fill-opacity',1)) if r else 1.0
clipcache={}
items=[]; stats=collections.Counter()
def url(v):
    m=re.match(r'url\(#([^)]+)\)',v or ''); return m.group(1) if m else None
def walk(e,M,clips,op):
    tag=e.tag.replace(NS,'')
    if tag in ('defs','clipPath','mask','linearGradient','radialGradient','filter','image','style','metadata'): return
    if e.get('transform'): M=mul(M,mat(e.get('transform')))
    cid=url(e.get('clip-path'))
    if cid and cid in ids:
        ce=ids[cid]; cm=[]
        for ch in ce: cm+=geom(ch,mul(M,mat(ch.get('transform'))))
        if cm: clips=clips+[cm]
    mid=url(e.get('mask'))
    if mid: op=op*maskop.get(mid,1.0)
    if tag=='use':
        ref=e.get(XL,'')[1:]; t=(1,0,0,1,float(e.get('x',0)),float(e.get('y',0)))
        if ref in ids: stats['use']+=1; walk_children_of_ref(ids[ref],mul(M,t),clips,op)
        return
    if tag in ('path','rect'):
        cm=geom(e,M); bb=bbox(cm)
        if not bb: return
        f=e.get('fill'); s=e.get('stroke')
        fo=float(e.get('fill-opacity',1)); so=float(e.get('stroke-opacity',1))
        sc=abs(M[0]*M[3]-M[1]*M[2])**0.5
        if f and f!='none':
            g=url(f); col=grad.get(g) if g else rgb(f)
            items.append({'k':'f','col':col,'grad':bool(g),'cm':cm,'bb':bb,'clips':clips,'op':op*fo})
        if s and s!='none':
            items.append({'k':'s','col':rgb(s),'w':float(e.get('stroke-width',1))*sc,'cm':cm,'bb':bb,'clips':clips,'op':op*so})
        return
    for ch in e: walk(ch,M,clips,op)
def walk_children_of_ref(e,M,clips,op): walk(e,M,clips,op)
sys.setrecursionlimit(10000)
for top in root:
    if top.tag==NS+'defs':
        for ch in top:
            if ch.tag==NS+'g' and (ch.get('id') or '').startswith('source-'): continue
            walk(ch,(1,0,0,1,0,0),[],1.0)
items=[it for it in items if it['bb'][2]-it['bb'][0]<11000]
print('items',len(items),stats)
# resolve clips
def contains(a,b,t=0.6): return a[0]<=b[0]+t and a[1]<=b[1]+t and a[2]>=b[2]-t and a[3]>=b[3]-t
out=[]; st=collections.Counter()
for it in items:
    bb=it['bb']; keep=[]; cm=it['cm']
    for c in it['clips']:
        cb=bbox(c)
        if isrect(c) and contains(cb,bb): continue
        keep.append(c)
    replaced=False
    if it['k']=='f' and keep and isrect(cm):
        # a rectangle painted through a shaped clip: the clip is the shape
        inner=[c for c in keep if contains(bb,bbox(c))]
        if inner:
            c=min(inner,key=lambda c:(bbox(c)[2]-bbox(c)[0])*(bbox(c)[3]-bbox(c)[1]))
            cm=c; bb=bbox(c); keep=[k for k in keep if k is not c and not (isrect(k) and contains(bbox(k),bb))]; replaced=True
    # a rect clip that only trims: intersect bbox for rect elements
    if keep and isrect(cm) and all(isrect(k) for k in keep):
        x0,y0,x1,y1=bb
        for k in keep:
            kb=bbox(k); x0=max(x0,kb[0]);y0=max(y0,kb[1]);x1=min(x1,kb[2]);y1=min(y1,kb[3])
        if x1<=x0 or y1<=y0: st['clipped away']+=1; continue
        if it['k']=='f':
            cm=[('M',[(x0,y0)]),('L',[(x1,y0)]),('L',[(x1,y1)]),('L',[(x0,y1)]),('Z',[])]; bb=(x0,y0,x1,y1); keep=[]; st['rect∩rect']+=1
    st[('replaced' if replaced else 'plain')+('+clip%d'%len(keep) if keep else '')]+=1
    o={'k':it['k'],'col':it['col'],'grad':it.get('grad',False),'cm':cm,'bb':bb,'op':round(it['op'],3),'clips':keep}
    if it['k']=='s': o['w']=it['w']
    out.append(o)
print(st)
json.dump(out,open('ai/a5all.json','w'))
