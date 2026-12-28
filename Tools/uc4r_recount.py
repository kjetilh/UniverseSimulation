"""Verify confirmation contrasts and inspect the small set of two-way paths."""
import csv
from collections import Counter,defaultdict
from dataclasses import astuple
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path.cwd()))
from Tools import run_uc4r as m


def recount(d):
    meta = json.loads((d/'UC4R_confirm.json').read_text())
    for name,base in (('sources',Path.cwd()), ('evidence',d)):
        for path,h in meta[name].items():
            assert hashlib.sha256((base/path).read_bytes()).hexdigest()==h
    starts = {x["world"]:x for x in map(json.loads,(d/'UC4R_confirm_starts.jsonl').read_text().splitlines())}
    assert len(starts)==meta["screened"]==320
    choices = {w for w,x in starts.items() if 'state' in x and x['x'] not in x['state']['units']}
    counts = defaultdict(Counter)
    groups = defaultdict(Counter)
    seen = set()
    for r in csv.DictReader(gzip.open(d/'UC4R_confirm_paths.csv.gz','rt')):
        w,a,i,mode = (r[k] for k in ('world','arm','rep','mode'))
        key = (w,a,int(i),mode)
        assert w in choices and key not in seen and 0<=int(i)<16
        seen.add(key)
        k = a+'_'
        c = Counter({k+n:int(r[n]) for n in ('x_hit','traversal','return','both','total')})
        c[k+'paths'] = 1
        c[k+'stops'] = int(int(r['ticks'])<48)
        assert int(r['return']) <= int(r['traversal']) <= int(r['x_hit'])
        counts[mode].update(c)
        if mode!='natural':
            assert int(r['traversal'])==int(r['x_hit'])==int(mode=='positive')
            continue
        groups[w].update(c)
        if r['return']=='1':
            inspect(starts[w],r)
    assert counts==meta["counts"] and len(seen)==len(choices)*96
    rows = list(csv.DictReader((d/'UC4R_confirm_worlds.csv').open()))
    assert len(rows)==len(groups)==len(choices)==meta['pairs']
    sizes=defaultdict(list)
    for r in rows:
        c=groups.pop(r['world'])
        assert all(int(r[k])==v for k,v in c.items())
        sizes[r['n']].append(c)
    for n,g in sizes.items():
        print(n,len(g),sum(g,Counter()))
    for k,test in meta['tests'].items():
        v=[[c['leaf_'+k]-c['core_'+k] for c in sizes[n]] for n in ('32','64')]
        flat=sum(v,[])
        pos,neg=sum(a>0 for a in flat),sum(a<0 for a in flat)
        assert [pos,flat.count(0),neg]==test['signs']
        p=sum(math.comb(pos+neg,j) for j in range(pos,pos+neg+1))/2**(pos+neg)
        den=len(flat)*16
        assert p==test['p'] and sum(flat)/den==test['difference']
        rng=random.Random(28122026)
        boot=sorted(sum(g[int(rng.random()*len(g))] for g in v for _ in g)/den for _ in range(20000))
        assert [boot[499],boot[19499]]==test['interval']
        assert len(flat)>=128 and boot[499]>0 and p<=.025 and test['verdict']=='supported'
    print(len(seen),'checked')


def inspect(rec,r):
    x,u,v = (rec[k] for k in ('x','u','v'))
    s,actor,y,_,_ = m.setup(rec)[r['arm']]
    rng=random.Random(int(r['seed']))
    h=hashlib.sha256()
    t=0
    events=[]
    for _ in range(int(r['attempts'])):
        e=m.law.attempt_step(s,rng)
        h.update((m.compact(astuple(e))+'\n').encode())
        if e.changed:
            t+=1
            assert u in s.adjacency[x]
            if e.kind in ('collapse','bud') and e.carried==x:
                events.clear()
            if t>24 and {e.source,e.target}=={x,u}:
                events.append((t,astuple(e)[2],e.source,e.target,e.kind,e.carried))
            if rec['world']=='r32-302' and (x in (e.source,e.target,e.carried) or y in (e.source,e.target,e.carried)):
                print(t,astuple(e)[1:6],sorted(s.adjacency[x]),s.units.count(x))
    assert h.hexdigest()==r['trace'] and t==48 and {e[2] for e in events}=={x,u}
    print(rec['world'],r['rep'],r['arm'],(x,u,v,y),events)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Assertions required")
    recount(Path(sys.argv[1]))
