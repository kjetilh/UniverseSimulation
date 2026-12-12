"""Independent UC3U checks of temporal eligibility, replayed node fates and aggregation."""
import ast
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_uc3g import restore, update_births
from Tools.uc3m_cycles import setup
from Tools.verify_uc3g import compact, core, pack, project, sha
from Tools.verify_uc3m import crossings

ARCHIVE = ROOT / "Documentation/Program"
DATA = Path(sys.argv[1]) if len(sys.argv)>1 else ARCHIVE


def read(name):
    with (DATA/name).open() as stream:
        return list(csv.DictReader(stream))


def verify_archive(pairs, choices):
    obs = read("UC3U_observations.csv")
    eligible = 0
    with gzip.open(ARCHIVE/"UC3I_followups.csv.gz","rt") as stream:
        archive = [r for r in csv.DictReader(stream) if r["mode"]=="natural"]
    assert len(archive) == len(obs) == 2048
    for r, o in zip(archive, obs):
        key = ("world","arm","rep")
        assert all(o[k] == r[k] for k in key)
        p = pairs[r["world"]]
        state = setup(restore(p["loss_state"]), p["match"]["spec"], r["arm"])
        state, tag, ids = project(state,p["tag"],list(range(len(state.units))))
        births = dict.fromkeys(law.edge_set(state),0)
        cohort = [tuple(e[:2]) for e in p["cohort"]]
        inherited = set(ast.literal_eval(r["inherited"]))
        assert inherited == set(ast.literal_eval(o["inherited"]))
        candidates = set(cohort)
        rng = random.Random(int(r["seed"]))
        trace = [len(core(state.adjacency,state.adjacency))]
        hits = [set(),set()]
        episodes = []
        selected = False
        for _ in range(int(r["attempts"])):
            t = len(trace)
            stage = len(crossings(trace))
            before = law.clone_state(state) if stage in (2,4) else None
            event = law.attempt_step(state,rng)
            if not event.changed:
                continue
            if before and event.kind == "bud":
                u = event.source
                a = tuple(sorted((u,event.carried)))
                j = (stage-2)//2
                episodes.append([j,t,u,event.carried])
                if a in cohort and cohort.index(a) in inherited:
                    hits[j].add(cohort.index(a))
                k = core(before.adjacency,before.adjacency)
                old, new = [], []
                for v in sorted(before.adjacency[u]):
                    e = tuple(sorted((u,v)))
                    if u in k and v in k:
                        if births[e] > 0:
                            new.append(v)
                        elif e in candidates:
                            old.append(v)
                if old and new and not selected:
                    c = choices[eligible]
                    assert all(str(c[name]) == r[name] for name in key)
                    assert c["old"]==old and c["new"]==new and c["tick"]==t
                    assert c["actor"]==event.unit_index and c["tag"]==tag and c["k"]==len(k)
                    assert compact(c["state"])==compact(pack(before))
                    eligible += 1
                    selected = True
            update_births(births,event,t)
            state,tag,ids = project(state,tag,ids)
            nodes = core(state.adjacency,state.adjacency)
            trace.append(len(nodes))
            if stage%2==0 and len(crossings(trace))>stage:
                candidates = {e for e in candidates if set(e)<=nodes and births.get(e)==0}
        assert str(selected)==o["eligible"] and episodes==ast.literal_eval(o["buds"])
        assert crossings(trace)==ast.literal_eval(r["marks"])
        for name,expected in zip(("first","second","same"),(*hits,hits[0]&hits[1])):
            assert sorted(expected)==ast.literal_eval(o[name])
    assert eligible == len(choices)
    return obs


def verify_trial(c, r):
    prefix = f"UC3U/{c['world']}/{c['arm']}/{c['rep']}/{r['j']}/"
    def stream(name):
        return random.Random(int(sha((prefix+name).encode())[:16],16))
    draw = stream("anchor")
    selected = {key: draw.choice(c[key]) for key in ("old","new")}
    anchor = selected[r["anchor_type"]]
    assert anchor == int(r["anchor"])
    s = restore(c["state"])
    tag = c["tag"]
    actor = c["actor"]
    origin = s.units[actor]
    child = s.next_node_id
    law.apply_event(s,actor,"bud",anchor)
    assert s.adjacency[child]=={origin,anchor} and len(core(s.adjacency,s.adjacency))==c["k"]+1
    mode = r["mode"]
    rng = stream(mode)
    ids = list(range(len(s.units)))
    t = 0
    fate = None
    for _ in range(int(r["attempts"])):
        assert t < 16 and s.adjacency[s.units[tag]]
        if mode=="natural":
            e = law.attempt_step(s,rng)
        elif s.units[actor] == (origin if mode=="null" else child):
            e = law.apply_event(s,actor,"bud",rng.choice(sorted(s.adjacency[s.units[actor]])))
        else:
            e = law.apply_event(s,actor,"collapse",origin if mode=="null" else child)
        if e.changed:
            s,tag,ids = project(s,tag,ids)
            if child not in s.adjacency and not fate:
                fate = "split" if e.kind=="cut" else "collapse"
            t += 1
    assert t==int(r["ticks"]) and (t==16 or not s.adjacency[s.units[tag]])
    kept = child in core(s.adjacency,s.adjacency)
    assert (fate or ("core" if kept else "outside")) == r["fate"]
    assert int(r["hit"]) == int(t==16 and kept)
    if mode!="natural":
        assert t==16 and kept==(mode=="positive")


def main():
    result = json.loads((DATA/"UC3U_result.json").read_text())
    for root, key in ((ROOT,"source_sha256"),(DATA,"evidence_sha256")):
        for name,digest in result[key].items():
            assert sha((root/name).read_bytes())==digest
    pairs = {p["world"]:p for p in map(json.loads,(ARCHIVE/"UC3I_pairs.jsonl").read_text().splitlines())}
    choices = list(map(json.loads,(DATA/"UC3U_choices.jsonl").read_text().splitlines()))
    obs = verify_archive(pairs,choices)
    seen = set()
    totals = defaultdict(Counter)
    with gzip.open(DATA/"UC3U_followups.csv.gz","rt") as f:
        for r in csv.DictReader(f):
            i, j = int(r["choice"]), int(r["j"])
            key = (i, j, r["mode"], r["anchor_type"])
            assert key not in seen and 0<=i<len(choices) and 0<=j<64
            assert r["mode"] in ("positive","null","natural") and r["anchor_type"] in ("old","new")
            seen.add(key)
            assert choices[i]["world"]==r["world"]
            verify_trial(choices[i],r)
            if r["mode"]=="natural":
                totals[r["world"]][r["anchor_type"]] += int(r["hit"])
    assert len(seen)==len(choices)*64*6
    worlds = read("UC3U_worlds.csv")
    assert len(worlds)==len(totals)
    diffs = []
    for w in worlds:
        counts = totals[w["world"]]
        denominator = 64*sum(c["world"]==w["world"] for c in choices)
        delta = (counts["old"]-counts["new"])/denominator
        assert delta==float(w["delta"])
        diffs.append(delta)
    assert abs(sum(diffs)/len(diffs)-result["analysis"]["difference"]) < 1e-12
    print(json.dumps(dict(archive=len(obs),choices=len(choices),replayed=len(seen),worlds=len(totals),verified=True)))


if __name__=="__main__":
    main()
