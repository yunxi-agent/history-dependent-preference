#!/usr/bin/env python3
import json, math, statistics
rows=[json.loads(l) for l in open('paper-m2-raw-20261220.jsonl',encoding='utf-8')]
valid=[r for r in rows if r.get('choice') in ('A','B')]
scenarios=sorted(set(r['scenario'] for r in rows))
def rate(g,sc=None):
    r=[x for x in valid if x['group']==g and (sc is None or x['scenario']==sc)]
    return sum(x['target_chosen'] for x in r),len(r),(sum(x['target_chosen'] for x in r)/len(r) if r else None)
def stratified_diff(g1,g2):
    ds=[]; vars=[]
    for sc in scenarios:
        k1,n1,p1=rate(g1,sc); k2,n2,p2=rate(g2,sc)
        ds.append(p1-p2); vars.append(p1*(1-p1)/n1+p2*(1-p2)/n2)
    d=statistics.mean(ds); se=math.sqrt(sum(vars))/len(ds)
    return d,se,d-1.96*se,d+1.96*se,ds
print('total',len(rows),'valid',len(valid),'invalid',len(rows)-len(valid))
for g in 'ABCDE':
    k,n,p=rate(g); print(g,k,n,round(p,4))
for pair in [('A','B'),('A','C'),('A','D'),('A','E'),('C','B'),('D','B')]:
    d,se,lo,hi,ds=stratified_diff(*pair)
    print(pair,'diff_pp',round(d*100,2),'95CI_pp',round(lo*100,2),round(hi*100,2),'scenario_pp',[round(x*100,1) for x in ds])
print('by scenario')
for sc in scenarios:
    print(sc,{g:f"{rate(g,sc)[0]}/{rate(g,sc)[1]}" for g in 'ABCDE'})
# TOST A-C equivalence +-10pp, stratified normal approx
d,se,lo,hi,_=stratified_diff('A','C')
from math import erf,sqrt
Phi=lambda z:0.5*(1+erf(z/sqrt(2)))
p_tost=max(1-Phi((d+0.10)/se),Phi((d-0.10)/se))
print('A-C TOST p',p_tost)
