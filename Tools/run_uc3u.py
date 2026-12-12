"""Replay UC3I buds, then intervene on their anchor before fresh UC3 follow-up."""
import argparse
import ast
import csv
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.local_growth_observer import _region
from Tools.run_uc3g import compact, dump_state, restore, sha, sign_test, write_csv
from Tools.uc3g_followup import _descendant
from Tools.uc3m_cycles import setup, edge

DATA = ROOT / "Documentation/Program"
ARMS = ("old", "new")
REPS = 64


def random_stream(row, j, label):
    key = f"UC3U/{row['world']}/{row['arm']}/{row['rep']}/{j}/{label}"
    return random.Random(int(sha(key.encode())[:16], 16))


def observe(pair, row):
    state = setup(restore(pair["loss_state"]), pair["match"]["spec"], row["arm"])
    state, tag, _ = _descendant(state, pair["tag"])
    rng = random.Random(int(row["seed"]))
    base = set(law.edge_set(state))
    cohort = [tuple(item[:2]) for item in pair["cohort"]]
    old = set(cohort)
    marks = ast.literal_eval(row["marks"])
    hits = [set(), set()]
    choice = None
    buds = []
    t = stage = 0
    for _ in range(int(row["attempts"])):
        before = law.clone_state(state) if stage in (2, 4) and choice is None else None
        event = law.attempt_step(state, rng)
        if not event.changed:
            continue
        t += 1
        if stage in (2, 4) and event.kind == "bud":
            u = event.source
            anchor = edge(u, event.carried)
            episode = stage // 2 - 1
            buds.append([episode, t, u, event.carried])
            if anchor in old:
                hits[episode].add(cohort.index(anchor))
            if before is not None:
                core = set(_region(before.adjacency, set(before.adjacency))["core_nodes"])
                neighbors = before.adjacency[u] & core if u in core else set()
                left = sorted(v for v in neighbors if edge(u, v) in old)
                right = sorted(v for v in neighbors if edge(u, v) not in base)
                if left and right:
                    choice = dict(world=row["world"], arm=row["arm"], rep=int(row["rep"]),
                                  n=pair["n"], tick=t, stage=stage, actor=event.unit_index,
                                  tag=tag, old=left, new=right, state=dump_state(before),
                                  k=len(core), actual=event.carried)
        if event.kind == "cut":
            state, tag, _ = _descendant(state, tag)
        current = law.edge_set(state)
        old.intersection_update(current)
        base.intersection_update(current)
        if stage < len(marks) and t == marks[stage][0]:
            region = _region(state.adjacency, set(state.adjacency))
            assert len(region["core_nodes"]) == marks[stage][1]
            if stage % 2 == 0:
                old.intersection_update(map(tuple, region["core_edges"]))
            stage += 1
    inherited = set(ast.literal_eval(row["inherited"]))
    assert stage == len(marks) and t == int(row["exposure"])
    assert inherited == ({cohort.index(e) for e in old} if stage == 5 else set())
    return dict(world=row["world"], arm=row["arm"], rep=int(row["rep"]),
                inherited=sorted(inherited), buds=buds, first=sorted(hits[0] & inherited),
                second=sorted(hits[1] & inherited), same=sorted(hits[0] & hits[1] & inherited),
                eligible=choice is not None), choice


def prepare(c, j):
    rng = random_stream(c, j, "anchor")
    starts = []
    for arm in ARMS:
        s = restore(c["state"])
        anchor = rng.choice(c[arm])
        e = law.apply_event(s, c["actor"], "bud", anchor)
        region = _region(s.adjacency, set(s.adjacency))
        assert e.born in region["core_nodes"] and len(region["core_nodes"]) == c["k"] + 1
        starts.append((s, e))
    assert len(law.edge_set(starts[0][0]) ^ law.edge_set(starts[1][0])) == 2
    return starts


def follow(start, bud, c, j, mode):
    s = law.clone_state(start)
    tag = c["tag"]
    rng = random_stream(c, j, mode)
    t = attempts = 0
    cause = ""
    while t < 16 and attempts < 16384 and s.adjacency[s.units[tag]]:
        if mode == "natural":
            e = law.attempt_step(s, rng)
        elif mode == "null" and t == 0:
            e = law.apply_event(s, bud.unit_index, "collapse", bud.source)
        elif t % 2 == int(mode == "null"):
            parent = s.units[bud.unit_index]
            e = law.apply_event(s, bud.unit_index, "bud", rng.choice(sorted(s.adjacency[parent])))
        else:
            e = law.apply_event(s, bud.unit_index, "collapse", parent)
        attempts += 1
        if not e.changed:
            continue
        t += 1
        if e.kind == "cut":
            s, tag, _ = _descendant(s, tag)
        if not cause and bud.born not in s.adjacency:
            cause = "collapse" if e.removed == bud.born else "split"
    core = _region(s.adjacency, set(s.adjacency))["core_nodes"]
    stop = "window" if t == 16 else "isolated" if not s.adjacency[s.units[tag]] else "cap"
    return dict(anchor=bud.carried, attempts=attempts, ticks=t, stop=stop,
                fate=cause or ("core" if bud.born in core else "outside"),
                hit=int(t == 16 and bud.born in core))


def analyze(rows, choices):
    groups = defaultdict(list)
    for r in rows:
        if r["mode"] == "natural":
            groups[r["world"], r["anchor_type"]].append(r["hit"])
    counts = Counter(c["world"] for c in choices)
    worlds = []
    for w, n in sorted({(c["world"], c["n"]) for c in choices}):
        rates = {}
        for a in ARMS:
            group = groups[w, a]
            assert len(group) == counts[w]*REPS
            rates[a] = mean(group)
        worlds.append(dict(world=w, n=n, choices=counts[w], **rates,
                           delta=mean([x-y for x,y in zip(groups[w,"old"], groups[w,"new"])])))
    if not worlds:
        return [], dict(verdict="no_choices")
    strata = [[w["delta"] for w in worlds if w["n"] == n] for n in (32,96)]
    rng = random.Random(20261212)
    boot = sorted(sum(sum(rng.choices(g, k=len(g))) for g in strata if g)/len(worlds)
                  for _ in range(20000))
    pos = sum(w["delta"] > 0 for w in worlds)
    neg = sum(w["delta"] < 0 for w in worlds)
    p = sign_test(pos, neg)
    limited = len(worlds) < 24 or any(r["stop"] == "cap" for r in rows)
    return worlds, dict(worlds=len(worlds), choices=len(choices),
                        rates={a:mean(w[a] for w in worlds) for a in ARMS},
                        difference=mean(w["delta"] for w in worlds),
                        interval=[boot[499],boot[19499]], signs=[pos,len(worlds)-pos-neg,neg],
                        sign_p=p, verdict="coverage_limited" if limited else
                        "advantage" if boot[499]>0 and p<=.05 else "advantage_not_demonstrated")


def run(out):
    out.mkdir(exist_ok=False)
    src = json.loads((DATA/"UC3I_result.json").read_text())
    for root, hashes in ((ROOT,src["source_sha256"]), (DATA,src["evidence_sha256"])):
        for name, digest in hashes.items():
            assert sha((root/name).read_bytes()) == digest
    pairs = {p["world"]:p for p in map(json.loads,(DATA/"UC3I_pairs.jsonl").read_text().splitlines())}
    observations, choices = [], []
    with gzip.open(DATA/"UC3I_followups.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            if row["mode"] == "natural":
                obs, choice = observe(pairs[row["world"]],row)
                observations.append(obs)
                if choice:
                    choices.append(choice)
    assert len(observations) == 2048
    write_csv(out/"UC3U_observations.csv", observations)
    (out/"UC3U_choices.jsonl").write_text("".join(compact(c)+"\n" for c in choices))
    rows, metrics = [], {}
    for mode in ("null","positive","natural"):
        for i,c in enumerate(choices):
            for j in range(REPS):
                for arm,(s,bud) in zip(ARMS,prepare(c,j)):
                    outcome = follow(s,bud,c,j,mode)
                    rows.append(dict(choice=i, world=c["world"], j=j, mode=mode, anchor_type=arm, **outcome))
        for arm in ARMS:
            subset = [r for r in rows if r["mode"]==mode and r["anchor_type"]==arm]
            metrics[mode+"/"+arm] = dict(total=len(subset), hits=sum(r["hit"] for r in subset),
                fates=dict(Counter(r["fate"] for r in subset)), stops=dict(Counter(r["stop"] for r in subset)))
            if mode != "natural":
                assert subset and all(r["ticks"]==16 and r["hit"]==int(mode=="positive") for r in subset)
        print(mode,metrics[mode+"/old"],metrics[mode+"/new"],flush=True)
    worlds, analysis = analyze(rows,choices)
    write_csv(out/"UC3U_worlds.csv",worlds)
    raw = out/"UC3U_followups.csv"
    write_csv(raw, rows)
    raw.with_suffix(".csv.gz").write_bytes(gzip.compress(raw.read_bytes(),mtime=0))
    raw.unlink()
    usage = {}
    for arm in ("preserved","rewired"):
        group = [r for r in observations if r["arm"]==arm]
        usage[arm] = {k:sum(bool(r[k]) for r in group) for k in ("inherited","first","second","same","eligible")}
        usage[arm]["either"] = sum(bool(r["first"] or r["second"]) for r in group)
    sources = ["Tools/run_uc3u.py","Documentation/Program/UC3U_protocol.md","Documentation/Program/UC3I_result.json"]
    result = dict(usage=usage,metrics=metrics,analysis=analysis,
                  source_sha256={k:sha((ROOT/k).read_bytes()) for k in sources},
                  evidence_sha256={p.name:sha(p.read_bytes()) for p in out.glob("UC3U_*")})
    (out/"UC3U_result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(usage,analysis)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    run(parser.parse_args().out)
