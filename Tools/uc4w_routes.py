"""Exploratory decomposition of first-tick bud probabilities on shared moves."""
from collections import Counter
from Tools.uc4w_measure import law,probe
from Tools.uc4v_hazard import weight


def distances(s,a,b):
    dist={a:0,b:0}
    todo=[a,b]
    for v in todo:
        for t in s.adjacency[v]:
            if t not in dist:
                todo.append(t)
                dist[t]=dist[v]+1
    return dist


def routes(pair,z):
    goal=(1<<len(z[2]))-1
    probs=[]
    distances_by_arm=[]
    for s in pair:
        dist=distances(s,*z[:2])
        distances_by_arm.append(dist)
        den=weight(s)
        hits={}
        for j,h in enumerate(s.units):
            for t in sorted(s.adjacency[h]):
                p=law.clone_state(s)
                law.apply_event(p,j,"bud",t)
                hits[j,h,t]=(1/(den*len(s.adjacency[h])),probe(p,z,True)==goal)
        probs.append(hits)
    out=Counter()
    for key in sorted(set(probs[0])|set(probs[1])):
        _,h,v=key
        (p,u),(q,t)=[a.get(key,(0,False)) for a in probs]
        if not p or not q:
            category="different"
        else:
            if abs(p-q)>1e-14:
                category="unequal"
            elif t==u:
                category="same"
            else:
                radius=min(d.get(y,10**6) for d in distances_by_arm for y in (h,v))
                category="touch" if not radius else "near" if radius==1 else "far"
        out[category+"_swap"]+=q*t
        out[category+"_undo"]+=p*u
    return out
