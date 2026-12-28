"""UC4R replay using the UC3 law, independent of the research runner and observer."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_local_growth_candidate import initialize
from Tools.verify_uc3g import check, compact, component, pack, sha
from Tools.verify_uc4e import project
from Tools.verify_uc4p import active_cores, compare, ledger, update


def peel(adj):
    """Ordinary 2-core, including components without movable units."""
    keep = set(adj)
    while keep:
        leaves = {v for v in keep if len(adj[v] & keep) < 2}
        if not leaves:
            break
        keep -= leaves
    return keep


def log(digest, event):
    # All StepEvent fields are scalar and in dataclass declaration order.
    digest.update((compact(tuple(vars(event).values())) + "\n").encode())


def extract(rec, n, i):
    world = f"r{n}-{i:03d}"
    seed = 202612280000 + 1000*n + i
    s, rng, _ = initialize(dict(run_id=world, role="candidate", n=n, units=n//4, seed=seed))
    expected = dict(world=world, n=n, seed=seed)
    transcript = hashlib.sha256()
    pending = set()
    before = peel(s.adjacency)
    while s.ticks < 3*n and s.attempts < 4096 and any(s.adjacency[h] for h in s.units):
        # Snapshot only core-core incidences possibly qualifying as a residual edge.
        edges = {v: before & s.adjacency[v] for v in before}
        e = law.attempt_step(s, rng)
        log(transcript, e)
        if not e.changed:
            continue
        current = peel(s.adjacency)
        pending = {(loss, x, u) for loss, x, u in pending if s.adjacency.get(x) == {u}}
        for x in before - current:
            ns = s.adjacency.get(x, set())
            if len(ns) == 1 and ns <= edges[x]:
                pending.add((s.ticks, x, next(iter(ns))))
        hosts = Counter(s.units)
        candidates = ((loss, x, u, v)
                      for loss, x, u in pending if u in current and hosts[u]
                      for v in s.adjacency[u] & current
                      if hosts[x] == hosts[v] and len(s.adjacency[v]) % 2 == 1)
        first = min(candidates, default=None)
        if first is not None:
            loss, x, u, v = first
            expected.update(loss=loss, x=x, u=u, v=v, actor=s.units.index(u), state=pack(s))
            break
        before = current
    expected.update(trace=transcript.hexdigest(), attempts=s.attempts, ticks=s.ticks)
    check(compact(expected) == compact(rec), f"{world}: prefix, checkpoint or selection mismatch")
    if "state" not in expected:
        return None
    selected = component(s.adjacency, u)
    actor = sum(h in selected for h in s.units[:expected["actor"]])
    local = project(s, u)
    check(local.units[actor] == u and local.adjacency[x] == {u}
          and set(local.adjacency) == selected, f"{world}: component or actor mismatch")
    return local, actor, x, u, v


def setup(selected, arm):
    s, actor, x, u, v = selected
    bound, spare = (x, v) if arm == "leaf" else (v, x)
    pre = set(active_cores(s))
    check({u, v} <= pre and x not in pre and s.units.count(x) == s.units.count(v)
          and ledger(s)[x] % 2 == ledger(s)[v] % 2, "Invalid comparison")
    copy = law.clone_state(s)
    y = s.next_node_id
    event = law.apply_event(copy, actor, "bud", bound)
    post = set(active_cores(copy))
    expected_units = s.units.copy()
    expected_units[actor] = y
    check(event.born == y and copy.units == expected_units and
          law.edge_set(copy) == law.edge_set(s) | {(u, y), (bound, y)} and
          post == pre | {y, bound} and ledger(copy)[y] == 1,
          "Unexpected change at intervention")
    return copy, actor, x, u, y, spare, pre, post


def plan(mode, y, u, spare):
    if mode == "null":
        return [("bud", u), ("collapse", y)] * 24
    if mode == "positive":
        return [("bud", u), ("collapse", u)] + [("slide", y, spare), ("slide", u, spare)] * 23
    return None


def replay(start, mode, seed):
    initial, actor, x, u, y, spare, pre, post = start
    s = law.clone_state(initial)
    moves = plan(mode, y, u, spare)
    rng = random.Random(seed)
    transcript = hashlib.sha256()
    q = ledger(s)
    unbroken = True
    ticks = attempts = 0
    changes = []
    while ticks < 48 and any(s.adjacency[h] for h in s.units):
        check(attempts < 16384, "Attempt cap reached")
        if moves is None:
            e = law.attempt_step(s, rng)
        else:
            e = law.apply_event(s, actor, *moves[ticks])
        attempts += 1
        log(transcript, e)
        if not e.changed:
            continue
        ticks += 1
        changes.append(e)
        update(q, e, s)
        unbroken = unbroken and u in s.adjacency.get(x, ())
    check(s.attempts == initial.attempts + attempts and s.ticks == initial.ticks + ticks and
          len(s.units) == len(initial.units) and ledger(s) == q, "Bad counters or q accounting")

    # Traverse backwards. A hop counts only if no later flip invalidates that visit.
    final = set(active_cores(s))
    eligible = {node for node in final if q[node] % 2 == 0}
    hits = set()
    for e in reversed(changes[24:]):
        if e.kind in ("bud", "collapse"):
            eligible.discard(e.carried)
        hits.update(eligible & {e.source, e.target})
    if moves is not None:
        check(ticks == 48 and ((not hits) if mode == "null" else (y in hits)),
              "Reference does not separate")
    if ticks < 48:
        check(not final and not hits, "Unexpected core at terminal stop")
    return dict(ticks=ticks, attempts=attempts, trace=transcript.hexdigest(), pre=len(pre),
                post=len(post), end=len(final), y_core=int(y in final), y_hit=int(y in hits),
                x_hit=int(x in hits), total=len(hits), old=len(hits & pre),
                added=len(hits - pre), lost=len(pre - hits), edge=int(unbroken))


def verify(out: Path):
    starts = {}
    prefix_attempts = 0
    seen = set()
    matched = Counter()
    with (out / "UC4R_starts.jsonl").open() as stream:
        for n in (32, 64):
            for i in range(256):
                rec = json.loads(next(stream))
                world = rec["world"]
                check(world not in seen, f"Repeated prefix {world}")
                seen.add(world)
                selected = extract(rec, n, i)
                prefix_attempts += rec["attempts"]
                if selected is None:
                    continue
                matched[n] += 1
                for arm in ("leaf", "core"):
                    starts[world, arm] = setup(selected, arm)
        check(next(stream, None) is None, "Unscheduled prefix")
    check(len(seen) == 512 and starts, "Incomplete prefix sample or no paired setups")
    counts, attempts, replays, y_hits, totals = (Counter() for _ in range(5))
    with gzip.open(out / "UC4R_paths.csv.gz", "rt", newline="") as stream:
        rows = csv.DictReader(stream)
        check(len(rows.fieldnames) == len(set(rows.fieldnames)), "Duplicate CSV column")
        for mode in ("null", "positive", "natural"):
            for (world, arm), start in starts.items():
                for rep in range(16):
                    seed = int(sha(f"UC4R/{world}/{rep}/{mode}".encode())[:16], 16)
                    # References have no random draws. Check every replicate against its
                    # own setup and mode's replay and recompute its assigned seed.
                    if mode == "natural" or rep == 0:
                        result = replay(start, mode, seed)
                        replays[mode] += 1
                    expected = dict(world=world, arm=arm, mode=mode, rep=rep, seed=seed, **result)
                    compare(next(rows, None), expected, f"{world}/{arm}/{mode}/{rep}")
                    counts[mode] += 1
                    attempts[mode] += result["attempts"]
                    y_hits[mode + "/" + arm] += result["y_hit"]
                    totals[mode + "/" + arm] += result["total"]
        check(next(rows, None) is None, "Unscheduled followup")
    names = ("UC4R_starts.jsonl", "UC4R_paths.csv.gz")
    audit = dict(verified=True, prefixes=len(seen), prefix_attempts=prefix_attempts,
                 matched_by_size=matched, pairs=sum(matched.values()), starts=len(starts),
                 paths=sum(counts.values()), by_mode=counts, attempts=sum(attempts.values()),
                 attempts_by_mode=attempts, replays_by_mode=replays, y_hits=y_hits, totals=totals,
                 sha256={name:sha((out/name).read_bytes()) for name in names})
    (out / "UC4R_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    print(compact(verify(parser.parse_args().out)))
