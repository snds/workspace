import json,collections,numpy as np
from scipy import ndimage
fr=json.load(open('ai/a5frame.json')); X0=fr['X0']+1233.68; Y0=fr['Y0']+486.211; S=fr['S']
mask=np.load('ai/ship-mask.npy'); print('mask',mask.shape,mask.dtype,mask.mean())
mask=ndimage.binary_dilation(mask.astype(bool),iterations=5); MH,MW=mask.shape
its=json.load(open('ai/a5all.json'))
RX0,RY0,RX1,RY1,K=640,262,1040,402,1.8
ROLE={'strong':'#37a6d1','mid':'#2a7193','dim':'#1c3c55','field':'#12202e','ground':'#000000'}
def role(c):
    if c is None: return None
    r,g,b=c
    if max(c)<40: return 'ground'
    if min(c)>235: return None
    if r>150 and b<140 and r-b>60: return 'strong' if (g>150 or r>225) else 'mid'
    lum=0.3*r+0.59*g+0.11*b
    if lum>150: return 'mid'
    if lum>118: return 'dim'
    return 'field'
def isleader(t): c=t['col']; return t['k']=='s' and c and c[0]>200 and 120<c[1]<200 and c[2]<110 and 4.5<=t['w']<=7.5 and (t['bb'][2]-t['bb'][0]>300 or t['bb'][3]-t['bb'][1]>300)
def px(bb): return ((bb[0]-X0)*S,(bb[1]-Y0)*S,(bb[2]-X0)*S,(bb[3]-Y0)*S)
def inmask(bb):
    a=px(bb); cx=int((a[0]+a[2])/2); cy=int((a[1]+a[3])/2)
    if not (0<=cx<MW and 0<=cy<MH): return False
    if mask[cy,cx]: return True
    x0,x1=max(0,int(a[0])),min(MW,int(a[2])+1); y0,y1=max(0,int(a[1])),min(MH,int(a[3])+1)
    return x1>x0 and y1>y0 and mask[y0:y1,x0:x1].mean()>0.7
def fmt(v):
    s='%.1f'%v; return s[:-2] if s.endswith('.0') else s
def dstr(cm):
    return dstr0(cm)
def dstr0(cm):
    out=[]
    for c,q in cm:
        if c=='Z': out.append('Z'); continue
        out.append(c+' '.join(fmt(((x-X0)*S-RX0)*K)+' '+fmt(((y-Y0)*S-RY0)*K) for x,y in q))
    return ''.join(out)
def bbc(cm):
    xs=[x for c,q in cm for x,y in q]; ys=[y for c,q in cm for x,y in q]; return (min(xs),min(ys),max(xs),max(ys))
def wc(w): return 0.6 if w<0.5 else (1 if w<1 else round(w*2)/2)
kept=[]; st=collections.Counter()
for t in its:
    if isleader(t): st['leader']+=1; continue
    ro=role(t['col'])
    if ro is None: st['white/none']+=1; continue
    if not inmask(t['bb']): st['outside']+=1; continue
    a=px(t['bb']); md=max(a[2]-a[0],a[3]-a[1])*K
    if a[2]<RX0 or a[0]>RX1 or a[3]<RY0 or a[1]>RY1: st['off region']+=1; continue
    if md<1.2: st['tiny']+=1; continue
    if md>2600: st['huge']+=1; continue
    if t['k']=='f' and (a[3]-a[1])>300 and (a[2]-a[0])<400: st['page slab']+=1; print('slab',[round(v) for v in a],t['op'],ro); continue
    if t['op']<0.99 and (a[3]-a[1])>200: st['page slab']+=1; continue
    clips=[]
    for c in t['clips']:
        cb=bbc(c)
        if all(abs(cb[i]-t['bb'][i])<1.5 for i in range(4)): continue      # a shape clipped by itself
        if cb[0]<=t['bb'][0]+1 and cb[1]<=t['bb'][1]+1 and cb[2]>=t['bb'][2]-1 and cb[3]>=t['bb'][3]-1 and (cb[2]-cb[0])*S>1500: continue  # whole-ship clip
        clips.append(dstr(c))
    kept.append((t['k'],ro,dstr(t['cm']),wc(t['w']*S*K) if t['k']=='s' else 0,t['op'],tuple(clips),md))
print(st,'kept',len(kept),'clipped',sum(1 for k in kept if k[5]),'translucent',sum(1 for k in kept if k[4]<0.99))
print(collections.Counter((k[0],k[1]) for k in kept))
print('opacity',collections.Counter(k[4] for k in kept).most_common(5))
runs=[]
for k,ro,dd,w,op,clips,md in kept:
    key=(k,ro,w,op,clips)
    if runs and runs[-1][0]==key: runs[-1][1].append(dd)
    else: runs.append([key,[dd]])
print('runs',len(runs))
W=int((RX1-RX0)*K); H=int((RY1-RY0)*K); defs=[]; body=[]; cid={}
for (k,ro,w,op,clips),L in runs:
    dd=''.join(L); o='' if op>=0.99 else ' opacity="%s"'%op
    el='<path fill="%s"%s d="%s"/>'%(ROLE[ro],o,dd) if k=='f' else '<path fill="none" stroke="%s" stroke-width="%s"%s d="%s"/>'%(ROLE[ro],w,o,dd)
    for c in clips:
        if c not in cid: cid[c]='c%d'%len(cid); defs.append('<clipPath id="%s"><path d="%s"/></clipPath>'%(cid[c],c))
        el='<g clip-path="url(#%s)">%s</g>'%(cid[c],el)
    body.append(el)
svg='<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%s" viewBox="0 0 %d %s"><defs>%s</defs>\n%s\n</svg>'%(W,H,W,H,''.join(defs),'\n'.join(body))
open('ai/Detail Nacelle.svg','w').write(svg); print('bytes',len(svg),'clipdefs',len(defs))
