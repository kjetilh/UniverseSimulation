"""Descriptive temporal order for a third node. Not a test or a natural frequency estimate."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools.run_uc4p import active_core, law, q, setups
from Tools.uc3g_match import component


def describe(out):
    timing = json.loads((out/"UC4P_timing.json").read_text())
    assert timing["post_hoc"] and sha256((ROOT/"Tools/uc4p_timing.py").read_bytes()).hexdigest() == timing["script_sha256"]
    counts = {arm:Counter() for arm in timing["path_counts"]}
    for hit in timing["hits"]:
        events = hit.get("changes")
        candidates = {}
        for c in hit["children"]:
            counts[hit["arm"]][c["parent_role"] + ("_even" if c["parent_even"] else "_odd")] += 1
            for t, b in c["next_birth"]:
                kind, _, src, _, anchor, child, _ = events[t-1]
                assert kind == "bud" and child == b and c["child"] in (src, anchor)
                flips = [i for i, ev in enumerate(events, 1)
                         if i > t and ev[0] in ("bud", "collapse") and ev[4] == b]
                assert len(flips) % 2 == 1
                later = any(b in ev[2:4] for ev in events[flips[-1]:])
                prior, both, moved = candidates.get(b, (False, False, False))
                candidates[b] = (prior or c["last"] < t, both or (c["last"] < t and c["parent_even"]), moved or later)
                counts[hit["arm"]]["parent_links"] += 1
        if not events:
            assert not candidates
            continue
        assert candidates
        candidates = list(candidates.values())
        counts[hit["arm"]].update(
            next_paths=1, next_nodes=len(candidates),
            before=sum(prior for prior, _, _ in candidates),
            both=sum(prior and first for prior, first, _ in candidates),
            both_and_moved=sum(prior and first and later for prior, first, later in candidates))
    for arm, rows in counts.items():
        assert sum(rows[k] for k in ("source_even", "anchor_even", "source_odd", "anchor_odd")) == timing["path_counts"][arm]["children"]
        assert rows["next_paths"] == timing["path_counts"][arm]["next"]
        assert rows["before"] >= timing["path_counts"][arm]["prior_to_next"]

    # Post-hoc illustration, selected for its short, readable sequence.
    case = next(h for h in timing["hits"] if h["world"] == "p64-117" and h["arm"] == "free" and h["rep"] == 9)
    rec = next(r for r in map(json.loads, (out/"UC4P_births.jsonl").read_text().splitlines())
               if r["world"] == case["world"])
    arm, c, state, _, _ = next(setups(rec))
    assert arm == "free" and c["w"] == 72
    seed = int(sha256(b"UC4P/p64-117/9/natural").hexdigest()[:16], 16)
    rng = random.Random(seed)
    ticks, frames = 0, []
    for _ in range(83):
        event = law.attempt_step(state, rng)
        if not event.changed:
            continue
        assert list(vars(event).values())[1:8] == case["changes"][ticks]
        ticks += 1
        if ticks in (11, 12, 22, 23, 24, 27, 28, 29, 30, 48):
            frames.append(dict(tick=ticks, edges=sorted(law.edge_set(state)), hosts=state.units[:],
                               core=sorted(active_core(state)), q={x:q(state,x) for x in state.adjacency}))
    triangle = {72,78,82}
    assert ticks == 48 and triangle <= active_core(state) and all(q(state,x)%2 == 0 for x in triangle)
    assert not triangle.intersection(state.units)
    assert all((triangle - {v}) <= state.adjacency[v] for v in triangle)
    assert len(component(state.adjacency, 72)) == 9
    return dict(post_hoc=True, counts=counts, example=dict(world=case["world"], rep=9, arm=arm, seed=seed,
                frames=frames, changes=case["changes"]), timing_sha256=sha256((out/"UC4P_timing.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d = Path(sys.argv[1])
    result = describe(d)
    (d/"UC4P_chain.json").write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
    print(json.dumps(result["counts"]))
