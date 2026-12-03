"""Re-run simulation and record diagnostics used in the revised paper."""
import json, numpy as np, sys, hashlib
from pathlib import Path
import revised as R
P=Path(__file__).parent
c=np.array([1,3,10]); a,b=R.split(R.rows(2026),2026)
def choices(a,b,key,c):
 t=R.fit(a,key,4,c); x,p=R.arrays(b,key); k=(x>=t[0]).astype(int)+(x>=t[1]); return k,p,t
k,p,t=choices(a,b,'score',c); m=p.mean(0); C=c[k].mean(); A=p[np.arange(len(b)),k].mean(); out={'python':sys.version,'numpy':np.__version__,'fixed_means':(100*m).tolist(),'matched_mix_success':float(100*np.dot(np.bincount(k,minlength=3)/len(k),m)),'base_frontier':float(100*R.frontier(m,c,C)),'ablations':{},'scenarios':{},'folds':[]}
for key in ['equal']+['drop'+str(i) for i in range(5)]:
 kk,pp,tt=choices(a,b,key,c);out['ablations'][key]={'changed_test_assignments':int(np.sum(kk!=k)),'thresholds':list(map(float,tt))}
for s in ['base','weak','null','length_shift','paraphrase','flat','specialist','price']:
 aa,bb=R.split(R.rows(2026,s),2026);cc=np.array([1,4,7]) if s=='price' else c;kk,pp,tt=choices(aa,bb,'score',cc);C=cc[kk].mean();out['scenarios'][s]={'mix':np.bincount(kk,minlength=3).tolist(),'thresholds':list(map(float,tt)),'n':len(bb),'cost':float(C),'fixed_means':(100*pp.mean(0)).tolist(),'frontier':float(100*R.frontier(pp.mean(0),cc,C)),'success':float(100*pp[np.arange(len(bb)),kk].mean())}
import random
r=R.rows(2026);fam=list(range(16));random.Random(5).shuffle(fam)
for i in range(4):
 f=fam[i::4];aa=[x for x in r if x['family'] not in f];bb=[x for x in r if x['family'] in f];assert not {x['query'].lower().strip() for x in aa}&{x['query'].lower().strip() for x in bb}; kk,pp,tt=choices(aa,bb,'score',c);out['folds'].append({'fold':i+1,'families':f,'mix':np.bincount(kk,minlength=3).tolist(),'cost':float(c[kk].mean()),'n':len(bb)})
# A feasible query-blind policy fitted to calibration only, at B=4.
_,pa=R.arrays(a,'score'); ma=pa.mean(0);B=4; options=[(ma[i]+(ma[j]-ma[i])*(B-c[i])/(c[j]-c[i]),i,j) for i in range(3) for j in range(i+1,3) if c[i]<=B<=c[j]];_,i,j=max(options);w=(B-c[i])/(c[j]-c[i]);out['calibration_blind']={'tiers':[i,j],'weights':[float(1-w),float(w)],'cost':B,'test_expected_success':float(100*((1-w)*m[i]+w*m[j]))}
(P/'diagnostics.json').write_text(json.dumps(out,indent=2))
# Recreate the plot from the freshly generated results.
import matplotlib.pyplot as plt
z=json.loads((P/'revised_results.json').read_text());fig,ax=plt.subplots(figsize=(5.5,3.2));
for key,lab,marker in [('score','Feature score','s'),('length','Length only','o'),('difficulty','Difficulty reference','^')]:
 v=[x for x in z if x['scenario']=='base' and x['seed']==2026 and x['key']==key];ax.plot([x['budget'] for x in v],[x['delta'] for x in v],marker=marker,label=lab)
ax.axhline(0,color='black',linestyle='--',linewidth=.8);ax.set_xlabel('Calibration budget');ax.set_ylabel('Excess (percentage points)');ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(P/'revised_figure.png',dpi=300);plt.close(fig)
print(json.dumps(out,indent=2))
