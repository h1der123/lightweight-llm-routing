import csv, re, random, math, statistics, json
from pathlib import Path
P=Path(__file__).parent
# Each family has a latent difficulty (0..1); simulated, not empirical LLM observations.
F=[('Define {x} in one sentence.',.12),('Translate the phrase about {x} into French.',.18),('List three examples of {x}.',.23),('Summarize the following description of {x}: {pad}',.30),('Compare {x} and {y} using three criteria.',.46),('Explain why {x} differs from {y} and give an example.',.49),('Calculate the total for {x} with a 12 percent discount and 8 percent tax.',.52),('Write a Python function to process {x} and handle invalid inputs.',.64),('Debug the following {x} function and explain the failure: {pad}',.73),('Prove that the proposed invariant for {x} holds for every input.',.85),('Design an algorithm for {x}, analyze complexity, and justify correctness.',.90),('Evaluate competing hypotheses about {x} and {y} under uncertain evidence.',.82),('What is {x}? {pad}',.16),('Give the meaning of {x} and {y}.',.28),('Find a counterexample to the claim about {x}.',.77),('Derive a formula for {x} and verify boundary cases.',.88)]
TOP=['queues','graphs','sorting','memory','networks','trees','sensors','arrays','caches','databases','strings','vectors','signals','files','threads','heaps','sets','matrices','robots','protocols']
PADS=['','Context: this is a classroom exercise.','Background information is available; assume ordinary conditions.','The explanation should be understandable to a reader who is new to the subject and wants a clear response.','Context: a project contains several components and the documentation describes their intended behavior in detail.']
COST=[1,3,10]
def features(q):
 w=re.findall(r'\b\w+\b',q.lower()); n=len(w)
 logic=sum(t in w for t in ['prove','derive','justify','counterexample','hypotheses','invariant','verify','correctness'])
 code=sum(t in w for t in ['python','function','debug','algorithm','complexity','inputs'])
 reasoning=sum(t in w for t in ['compare','explain','calculate','evaluate','design','criteria','tax','discount'])
 return n, min(logic,3),min(code,3),min(reasoning,3),w.count('and')
def score(q):
 n,l,c,r,a=features(q); return .015*min(n,30)+.30*l+.25*c+.16*r+.07*min(a,3)
def generate(seed=2026):
 rng=random.Random(seed); rows=[]
 for i in range(2400):
  f=i%len(F); template,d=F[f]; x,y=rng.sample(TOP,2); pad=rng.choice(PADS); q=template.format(x=x,y=y,pad=pad).strip(); d=max(0,min(1,d+rng.uniform(-.16,.16)))
  # Conditional response probabilities: model tiers are hypothetical.
  p=[max(.02,min(.99,v)) for v in (.99-.78*d,.99-.38*d,.995-.12*d)]
  rows.append(dict(id=i, family=f, split='validation' if i%5==0 else 'test',query=q,difficulty=d, length=features(q)[0],score=score(q),p0=p[0],p1=p[1],p2=p[2]))
 return rows
def metric(rows, choices):
 return sum(COST[k] for k in choices)/len(rows), sum(r['p'+str(k)] for r,k in zip(rows,choices))/len(rows)
def choose(v,a,b): return 0 if v<a else 1 if v<b else 2
def fit(rows,key,budget):
 vals=sorted(set(r[key] for r in rows)); grid=sorted(set([min(vals)-1,max(vals)+1]+[vals[int(i*(len(vals)-1)/30)] for i in range(31)])); best=None
 for a in grid:
  for b in grid:
   if b<a: continue
   ch=[choose(r[key],a,b) for r in rows]; c,p=metric(rows,ch)
   if c<=budget and (best is None or (p,-c)>(best[0],-best[1])): best=(p,c,a,b)
 return best[2:]
def main():
 rows=generate(); v=[r for r in rows if r['split']=='validation']; t=[r for r in rows if r['split']=='test']; out=[]
 def add(name,ch):
  c,p=metric(t,ch); out.append(dict(policy=name,cost=c,expected_success=p,small=ch.count(0),medium=ch.count(1),large=ch.count(2)))
 for k in range(3): add(['Always small','Always medium','Always large'][k],[k]*len(t))
 thresholds={}
 for key,name in [('length','Length only'),('score','Feature score')]:
  a,b=fit(v,key,4); thresholds[key]=[a,b]; add(name,[choose(r[key],a,b) for r in t])
 ch=[choose(r['score'],*thresholds['score']) for r in t]; random.Random(71).shuffle(ch); add('Random matched mix',ch)
 # Exact expected outcomes avoid Monte Carlo noise in response correctness.
 with open(P/'queries.csv','w',newline='') as f: w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
 with open(P/'results.csv','w',newline='') as f: w=csv.DictWriter(f,fieldnames=out[0]); w.writeheader(); w.writerows(out)
 sensitivity=[]
 for budget in [2,3,4,5,6,8]:
  for key in ['length','score']:
   a,b=fit(v,key,budget); c,p=metric(t,[choose(r[key],a,b) for r in t]); sensitivity.append(dict(budget=budget,policy=key,cost=c,expected_success=p))
 with open(P/'sensitivity.csv','w',newline='') as f: w=csv.DictWriter(f,fieldnames=sensitivity[0]); w.writeheader(); w.writerows(sensitivity)
 print(json.dumps({'thresholds':thresholds,'results':out,'sensitivity':sensitivity},indent=2)); (P/'summary.json').write_text(json.dumps({'thresholds':thresholds,'results':out,'sensitivity':sensitivity},indent=2))
if __name__=='__main__': main()
