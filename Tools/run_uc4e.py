"""Predeclared pilot and confirmation of UC4E interventions."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import random
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc3g import compact, restore, sha, sign_test
from Tools.uc4e import ARMS, MODES, REPS, birth, intervene, simulate

SOURCES = ["Documentation/Program/UC4E_protocol.md"] + [
    "Tools/"+name+".py" for name in ("run_uc4e","uc4e","run_uc3g","uc3g_match",
        "local_change_candidate","local_growth_candidate","local_growth_observer",
        "run_local_change_candidate","run_local_growth_candidate")]
PHASES = {"pilot":range(16),"confirm":range(16,64)}


def contrasts(r):
    gain_on = r["three_on"]-r["two_on"]
    gain_off = r["three_off"]-r["two_off"]
    return dict(extra=gain_on, move=r["two_off"]-r["two_on"],
                interaction=gain_on-gain_off, bare_move=r["bare_off"]-r["bare_on"])


def inference(worlds, key, confirm, censored):
    groups = [[w[key] for w in worlds if w["n"]==n] for n in (16,32)]
    values = groups[0]+groups[1]
    pos = sum(v>0 for v in values)
    neg = sum(v<0 for v in values)
    p = sign_test(pos,neg)
    rng = random.Random(16122026)
    boot = sorted(sum(sum(rng.choices(g,k=len(g))) for g in groups if g)/len(values)
                  for _ in range(20000))
    low, high = boot[499],boot[19499]
    verdict = "exploratory"
    if confirm:
        verdict = ("insufficient" if len(values)<64 or censored else
                   "supported" if low>0 and p<=0.0125 else "not_demonstrated")
    return dict(delta=mean(values), by_size=[mean(g) if g else None for g in groups],
                interval=[low,high], signs=[pos,len(values)-pos-neg,neg], p=p, verdict=verdict)


def analyze(records, paths, phase):
    data = defaultdict(list)
    for r in paths:
        data[r["world"],r["arm"],r["mode"]].append(r)
    controls, outcomes, counts = {}, {}, []
    for a in ARMS:
        for m in MODES:
            group = [r for r in paths if r["arm"]==a and r["mode"]==m]
            assert len(group)==len(records)*REPS
            info = {"total":len(group)}
            for h in (16,48):
                info["states"+str(h)] = dict(Counter(r[f"state{h}"] for r in group))
                info["used"+str(h)] = sum(r[f"used{h}"] for r in group)
            if m=="natural":
                if a in ("bare_on","two_on"):
                    info["relief16"] = dict(Counter(
                        r["first_relief"] if 0<r["first_relief_tick"]<=16 else
                        "collapse_first" if 0<r["collapse"]<=16 else "other" for r in group))
                info["third16"] = sum(0<=r["third"]<=16 for r in group)
                info["flip16"] = sum(0<r["flip"]<=16 for r in group)
                info["departure16"] = sum(0<r["departure"]<=16 for r in group)
                outcomes[a] = info
            else:
                controls[a+"/"+m] = info
    for record in records:
        row = dict(phase=phase,world=record["world"],n=record["n"])
        for arm in ARMS:
            group=data[row["world"],arm,"natural"]
            assert {r["rep"] for r in group}==set(range(REPS))
            row[arm]=mean(r["state16"]=="core" for r in group)
        counts.append(dict(**row,**contrasts(row)))
    cap = sum(r["state48"]=="cap" for r in paths)
    results = {k:inference(counts,k,phase=="confirm",cap) for k in contrasts(counts[0])}
    return counts,dict(worlds=len(counts),censored=cap,controls=controls,outcomes=outcomes,tests=results)


def run(out,phase):
    out.mkdir(parents=True,exist_ok=True)
    target=out/f"UC4E_{phase}.json"
    if target.exists():
        raise FileExistsError(target)
    sources={s:sha((ROOT/s).read_bytes()) for s in SOURCES}
    if phase=="confirm":
        pilot=json.loads((out/"UC4E_pilot.json").read_text())
        assert pilot["sources"]==sources
    births=[birth(n,i) for n in (16,32) for i in PHASES[phase]]
    records=[r for r in births if "state" in r]
    print(phase,len(records),"births",flush=True)
    paths=[]
    for mode in MODES:
        for record in records:
            start=restore(record["state"])
            for arm in ARMS:
                s,y=intervene(start,record,arm)
                for rep in range(REPS):
                    observation=simulate(s,record,y,rep,mode)
                    if mode!="natural":
                        for h in (16,48):
                            assert (observation[f"state{h}"]=="core")==bool(observation[f"used{h}"])==(mode=="positive")
                        assert observation["state48"]==("collapsed" if mode=="null" else "core")
                    paths.append(dict(world=record["world"],arm=arm,rep=rep,mode=mode,**observation))
        print(phase,mode,"done",flush=True)
    counts,summary=analyze(records,paths,phase)
    append=phase=="confirm"
    with (out/"UC4E_births.jsonl").open("a" if append else "w") as f:
        for rec in births:
            f.write(compact(rec)+"\n")
    for name,rows in (("UC4E_paths.csv.gz",paths),("UC4E_worlds.csv",counts)):
        op=gzip.open if name.endswith(".gz") else open
        with op(out/name,"at" if append else "wt",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            if not append:
                writer.writeheader()
            writer.writerows(rows)
    summary["sources"]=sources
    if append:
        summary["evidence"]={p.name:sha(p.read_bytes()) for p in out.glob("UC4E_*")}
    target.write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(compact(summary["tests"]),flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
