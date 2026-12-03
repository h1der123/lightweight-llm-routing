import experiment as E, numpy as np, random, csv, json, sys
from pathlib import Path
P=Path(__file__).parent

def split(rows,seed):
 keys=sorted({r['query'].lower().strip() for r in rows}); random.Random(seed+900).shuffle(keys); cal=set(keys[:len(keys)//5]); a=[r for r in rows if r['query'].lower().strip() in cal]; b=[r for r in rows if r['query'].lower().strip() not in cal]; assert not {r['query'].lower().strip() for r in a}&{r['query'].lower().strip() for r in b}; return a,b

def arrays(rows,key):
 return np.array([r[key] for r in rows]),np.array([[r['p'+str(k)] for k in range(3)] for r in rows])
def fit(rows,key,B,c):
 x,p=arrays(rows,key); v=np.unique(x); g=np.unique(np.r_[v[0]-1,v[np.arange(31)*(len(v)-1)//30],v[-1]+1]); best=None
 for a in g:
  for b in g[g>=a]:
   k=(x>=a).astype(int)+(x>=b); cost=c[k].mean(); acc=p[np.arange(len(x)),k].mean()
   if cost<=B and (best is None or (acc,-cost)>best[:2]): best=(acc,-cost,a,b)
 return best[2:]
def frontier(m,c,C):
 return max(m[i]+(m[j]-m[i])*(C-c[i])/(c[j]-c[i]) for i in range(3) for j in range(i+1,3) if c[i]<=C<=c[j])
def run(a,b,key,B,c):
 t=fit(a,key,B,c); x,p=arrays(b,key); k=(x>=t[0]).astype(int)+(x>=t[1]); C=c[k].mean(); A=p[np.arange(len(x)),k].mean(); return dict(cost=float(C),success=float(A*100),delta=float((A-frontier(p.mean(0),c,C))*100),over=float(max(0,C-B)),n=len(b),thresholds=list(map(float,t)),mix=np.bincount(k,minlength=3).tolist())
def rows(seed,scenario='base'):
 r=E.generate(seed); rng=random.Random(seed+800); ds=[x['difficulty'] for x in r]; rng.shuffle(ds)
 for i,x in enumerate(r):
  d=x['difficulty']; q=x['query'];
  if scenario=='weak': d=.25*d+.75*ds[i]
  if scenario=='null': d=ds[i]
  if scenario=='length_shift': q=(q+' '+E.PADS[-1]*3) if d<.35 else ('Resolve '+q.split()[1] if d>.65 else q)
  if scenario=='paraphrase':
   for old,new in [('prove','establish'),('derive','obtain'),('justify','support'),('counterexample','exception'),('hypotheses','claims'),('invariant','property'),('verify','check'),('correctness','validity'),('python','script'),('function','routine'),('debug','repair'),('algorithm','procedure'),('complexity','efficiency'),('inputs','arguments'),('compare','contrast'),('explain','describe'),('calculate','compute'),('evaluate','assess'),('design','construct'),('criteria','standards'),('tax','levy'),('discount','rebate')]:
    import re
    q=re.sub(r'\b'+old+r'\b',new,q,flags=re.I)
  x['query']=q; x['difficulty']=d; f=np.minimum(E.features(q),[30,3,3,3,3]); w=np.array([.015,.30,.25,.16,.07]); x['length']=E.features(q)[0]; x['score']=float(f@w); x['equal']=float(sum(f/np.array([30,3,3,3,3]))); 
  for j in range(5): x['drop'+str(j)]=float(f@w-f[j]*w[j])
  p=np.array([.99-.78*d,.99-.38*d,.995-.12*d]);
  if scenario=='flat': p=np.array([.90-.35*d,.94-.35*d,.98-.35*d])
  if scenario=='specialist': p[0]+=.25*(x['family'] in [7,8,10]); p[1]+=.20*(x['family'] in [9,14,15]); p[2]-=.15*(x['family'] in [7,8,10])
  for j in range(3): x['p'+str(j)]=float(np.clip(p[j],.02,.99))
 return r
out=[]; c=np.array([1,3,10]);
def add(a,b,key,B,c,**meta): out.append(dict(**meta,key=key,budget=B,**run(a,b,key,B,c)))
for seed in [2026]+list(range(1,31)):
 r=rows(seed); a,b=split(r,seed)
 for B in ([2,3,4,5,6,8] if seed==2026 else [4]):
  for key in ['score','length','difficulty']: add(a,b,key,B,c,scenario='base',seed=seed,fold=-1)
 if seed==2026:
  print('split',len(a),len(b),len({x['query'] for x in a}),len({x['query'] for x in b}))
  for key in ['equal']+['drop'+str(i) for i in range(5)]: add(a,b,key,4,c,scenario='ablation',seed=seed,fold=-1)
for s in ['weak','null','length_shift','paraphrase','flat','specialist','price']:
 r=rows(2026,s); a,b=split(r,2026)
 for key in ['score','length']: add(a,b,key,4,np.array([1,4,7]) if s=='price' else c,scenario=s,seed=2026,fold=-1)
r=rows(2026); fam=list(range(16)); random.Random(5).shuffle(fam)
for i in range(4):
 f=fam[i::4]; a=[x for x in r if x['family'] not in f]; b=[x for x in r if x['family'] in f]; print('fold',i,f); assert not {x['query'] for x in a}&{x['query'] for x in b}
 for key in ['score','length']: add(a,b,key,4,c,scenario='family',seed=2026,fold=i)
(P/'revised_results.json').write_text(json.dumps(out,indent=2)); print(sys.version)
