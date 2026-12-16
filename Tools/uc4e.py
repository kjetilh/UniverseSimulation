"""Local UC3 interventions and node-centred observations for UC4E."""
from dataclasses import astuple
import hashlib
import random

from Tools import local_growth_candidate as law
from Tools.local_growth_observer import _region
from Tools.run_local_growth_candidate import initialize
from Tools.run_uc3g import compact, dump_state, sha
from Tools.uc3g_match import component

ARMS = ("bare_on", "bare_off", "two_on", "two_off", "three_on", "three_off")
MODES = ("null", "positive", "natural")
REPS = 8


def birth(n, i):
    world = f"e{n}-{i:02d}"
    seed = 202612160000 + 1000*n + i
    s, rng, _ = initialize(dict(run_id=world, n=n, role="candidate", seed=seed, units=n//4))
    trace = hashlib.sha256()
    data = dict(world=world, n=n, seed=seed, index=i)
    while s.attempts < 4096 and any(s.adjacency[h] for h in s.units):
        event = law.attempt_step(s, rng)
        trace.update((compact(astuple(event))+"\n").encode())
        if event.kind == "bud" and event.changed:
            data.update(w=event.born, u=event.source, v=event.carried, actor=event.unit_index,
                        state=dump_state(s))
            break
    return dict(**data, attempts=s.attempts, prefix_sha256=trace.hexdigest())


def visit(s, actor, anchor, destination):
    law.apply_event(s, actor, "bud", anchor)
    law.apply_event(s, actor, "collapse", destination)


def intervene(start, record, arm):
    s = law.clone_state(start)
    w, u, v, actor = (record[k] for k in ("w", "u", "v", "actor"))
    target = w if arm.endswith("_on") else u
    y = None
    if arm.startswith("bare"):
        visit(s, actor, u, target)
    else:
        visit(s, actor, u, u)
        y = law.apply_event(s, actor, "bud", w if arm.startswith("three") else v).born
        visit(s, actor, u, u)
        visit(s, actor, w, target)
    assert s.units[actor] == target and s.units.count(w) == int(target == w)
    assert len(s.adjacency[w]) == 2 + int(arm.startswith("three"))
    assert s.ticks-start.ticks == (2 if y is None else 7)
    return s, y


def localize(s, w, actor):
    nodes = component(s.adjacency, w)
    ids = [i for i, h in enumerate(s.units) if h in nodes]
    if len(nodes) != len(s.adjacency):
        s = law.GrowthState({k:s.adjacency[k].copy() for k in nodes}, [s.units[i] for i in ids],
                            s.ticks, s.attempts, s.next_node_id)
    return s, ids.index(actor) if actor in ids else None


def null_steps(on, w, u, y):
    if y is not None:
        if on:
            yield "bud", u
            yield "collapse", u
        yield "bud", y
        yield "collapse", y
        yield "collapse", u
    if y is not None or not on:
        yield "bud", w
        yield "collapse", w
    yield "collapse", u


def q(s, w):
    return len(s.adjacency[w])-s.units.count(w)


def simulate(start, record, y, rep, mode, keep=None):
    w, u, actor = (record[k] for k in ("w","u","actor"))
    s, actor = localize(law.clone_state(start), w, actor)
    seed = int(sha(f"UC4E/{record['world']}/{rep}/{mode}".encode())[:16],16)
    rng = random.Random(seed)
    on = s.units[actor] == w
    instructions = null_steps(on,w,u,y)
    initially_exposed = on and len(s.adjacency[w]) == 2 and s.units.count(w) == 1
    initial = q(s,w)
    previous = initial
    result = dict(seed=seed, initial_q=initial, third=0 if len(s.adjacency[w])==3 else -1,
                  departure=-1, flip=-1, collapse=-1, first_relief="", first_relief_tick=-1)
    t = attempts = last_visit = 0
    stop = ""
    trace = hashlib.sha256()
    for horizon in (16,48):
        while t < horizon and not stop:
            if not s.units or not s.adjacency[w]:
                stop = "inactive"
                break
            if attempts >= 16384:
                stop = "cap"
                break
            if mode == "natural":
                e = law.attempt_step(s,rng)
            elif mode == "null":
                e = law.apply_event(s,actor,*next(instructions))
            else:
                e = law.apply_event(s,actor,"collapse" if t%2 else "bud", (w if on else u) if t%2 else (u if on else w))
            attempts += 1
            trace.update((compact(astuple(e))+"\n").encode())
            if not e.changed:
                continue
            t += 1
            if w in (e.source,e.target) or (e.kind=="bud" and e.carried==w):
                last_visit = t
            if keep is not None:
                keep.append([t,*astuple(e)])
            if e.removed == w:
                assert previous == 1 and (initial%2 or result["flip"]>0)
                result["collapse"] = t
                stop = "collapsed"
                break
            if e.kind == "cut":
                s, actor = localize(s,w,actor)
            current = q(s,w)
            passive = e.kind in ("bud","collapse") and e.carried == w
            assert (current-previous)%2 == int(passive)
            if passive and result["flip"] < 0:
                result["flip"] = t
            previous = current
            if result["third"]<0 and len(s.adjacency[w])>=3:
                result["third"] = t
            if result["departure"]<0 and e.source==w:
                result["departure"] = t
            if not result["first_relief"] and initially_exposed:
                neighbors = s.adjacency[w]
                if len(neighbors)!=2 or s.units.count(w)!=1 or max(neighbors) not in s.adjacency[min(neighbors)]:
                    result["first_relief"] = ("departure_"+e.kind if e.source==w else "external_"+e.kind)
                    result["first_relief_tick"] = t
        if not stop and (not s.units or not s.adjacency[w]):
            stop = "inactive"
        status = stop or ("core" if w in _region(s.adjacency,set(s.adjacency))["core_nodes"] else "outside")
        result[f"state{horizon}"] = status
        result[f"used{horizon}"] = int(status=="core" and last_visit>horizon//2)
    result.update(ticks=t,attempts=attempts,trace_sha256=trace.hexdigest())
    return result
