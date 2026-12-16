"""UC4P. A paired, two-window test of transfer to new nodes under UC3."""
from collections import Counter
import csv
from dataclasses import astuple
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Tools import local_growth_candidate as law
from Tools.run_uc3g import compact, restore, sha, sign_test, write_csv
from Tools.uc4e import localize, q, visit
from Tools.uc4e_later import select
from Tools.uc3g_match import component
from Tools.local_growth_observer import _region

SIZES = (64, 96)
REPS = 16
METRICS = ("w_bud", "w_even", "w_active", "w_used", "w_hit", "w_source",
           "w_anchor", "union_hit", "all_hit", "w_both", "w_next", "direct_count",
           "union_count", "all_count", "protected_source", "protected_anchor")
TESTS = (("direct", "w_hit", "other"), ("union", "union_count", "other"),
         ("all", "all_count", "other"), ("placement", "w_hit", "double"))


def even_nodes(s):
    hosts = Counter(s.units)
    return {v for v, ns in s.adjacency.items() if (len(ns) - hosts[v]) % 2 == 0}


def active_core(s):
    unseen = set(s.units)
    active = set()
    while unseen:
        host = next(iter(unseen))
        part = component(s.adjacency, host)
        unseen -= part
        if len(part) > 1:
            active.update(_region(s.adjacency, part)["core_nodes"])
    return active


def setups(record):
    for key, c in record["found"].items():
        base = restore(c["state"])
        w, u, v, j = (c[k] for k in ("w", "u", "v", "helper"))
        odd = q(base, v) % 2
        if key == "free":
            s, a = localize(base, w, c["actor"])
            yield "free", c, s, a, odd
            continue
        group = {}
        for name, anchor in (("other", v), ("help", w), ("double", w)):
            copy = law.clone_state(base)
            y = law.apply_event(copy, j, "bud", anchor).born
            if name == "double":
                visit(copy, j, w, w)
            else:
                visit(copy, j, u, y)
            state, a = localize(copy, w, c["actor"])
            assert state.units[a] == w and copy.ticks == base.ticks + 3
            group[name] = state
        other, help_w, double = group.values()
        assert law.edge_set(other) ^ law.edge_set(help_w) == {(v, y), (w, y)}
        assert other.units == help_w.units
        assert help_w.adjacency == double.adjacency
        assert sum(a != b for a, b in zip(help_w.units, double.units)) == 1
        assert active_core(other) == active_core(help_w) == active_core(double)
        assert len(even_nodes(help_w)) - len(even_nodes(other)) == 2 * (1 - odd)
        for name, state in group.items():
            yield name, c, state, a, odd


def reference(s, a, w, u, t, mode, d):
    if mode == "null":
        return law.apply_event(s, a, "bud", u) if t % 2 else law.apply_event(s, a, "collapse", w)
    if t < 3:
        return law.apply_event(s, a, "bud", u)
    if t % 2:
        return law.apply_event(s, a, "collapse", u)
    return law.apply_event(s, a, "bud", d if t < 48 else w)


def observe(start, actor, c, seed, mode):
    s = law.clone_state(start)
    rng = random.Random(seed)
    w, v, u = (c[k] for k in ("w", "v", "u"))
    initial = len(even_nodes(s))
    expected = initial
    digest = hashlib.sha256()
    born, late, used, guarded = {}, {}, set(), set()
    t = attempts = 0
    d = s.next_node_id
    while t < 48 and any(s.adjacency[h] for h in s.units):
        if attempts == 16384:
            raise RuntimeError("Attempt cap reached")
        before = w in s.adjacency and q(s, w) % 2 == 0
        e = (law.attempt_step(s, rng) if mode == "natural"
             else reference(s, actor, w, u, t + 1, mode, d))
        attempts += 1
        digest.update((compact(astuple(e)) + "\n").encode())
        if not e.changed:
            continue
        t += 1
        if e.kind in ("bud", "collapse"):
            expected += 1 if q(s, e.carried) % 2 == 0 else -1
        if e.kind == "bud":
            (born if t <= 24 else late)[e.born] = (e.source, e.carried)
            if before and w in born.get(e.born, ()):
                guarded.add(e.born)
        if t > 24:
            used.update((e.source, e.target))
            if e.kind == "bud":
                used.add(e.carried)
    even, core = even_nodes(s), active_core(s)
    assert len(even) == expected
    if t < 48:
        assert not core
    direct = {b for b, parents in born.items() if w in parents}
    union = {b for b, parents in born.items() if w in parents or v in parents}
    hits = set(born) & even & core & used
    success = hits & direct
    sources = {b for b in success if born[b][0] == w}
    anchors = success - sources
    together = w in even & core and bool(component(s.adjacency, w) & success)
    again = any(success.intersection(parents) for b, parents in late.items() if b in even & core)
    indicators = (direct, direct & even, direct & even & core, direct & core & used, success,
                  sources, anchors, hits & union, hits, together, again)
    values = [int(bool(x)) for x in indicators] + [len(success), len(hits & union), len(hits),
              int(bool(guarded & sources)), int(bool(guarded & anchors))]
    return dict(seed=seed, ticks=t, attempts=attempts, trace_sha256=digest.hexdigest(),
                initial_p=initial, final_p=len(even), **dict(zip(METRICS, values, strict=True)))


def contrast(pairs, metric, control):
    diffs = [(g["help"]["n"], (g["help"][metric] - g[control][metric]) / REPS) for g in pairs]
    groups = [[x for size, x in diffs if size == n] for n in SIZES]
    m = len(diffs)
    if not m:
        return dict(worlds=0, verdict="insufficient")
    rng = random.Random(20261216)
    boot = sorted(sum(sum(rng.choices(g, k=len(g))) for g in groups if g) / m for _ in range(20000))
    pos, neg = (sum(x * sign > 0 for _, x in diffs) for sign in (1, -1))
    p = sign_test(pos, neg)
    verdict = "insufficient" if m < 128 else "supported" if boot[499] > 0 and p <= .0125 else "not_demonstrated"
    return dict(worlds=m, metric=metric, control=control, difference=sum(x for _, x in diffs) / m,
                signs=[pos, m-pos-neg, neg], p=p, interval=[boot[499], boot[19499]], verdict=verdict)


def run(out):
    if not __debug__:
        raise RuntimeError("Assertions required")
    out.mkdir(exist_ok=False)
    records = [select(n, i, 202612230000, "p") for n in SIZES for i in range(128)]
    (out/"UC4P_births.jsonl").write_text("".join(compact(r)+"\n" for r in records))
    starts = [(r, *setup) for r in records for setup in setups(r)]
    worlds, pairs, stages = [], {}, {}
    with gzip.GzipFile(str(out/"UC4P_paths.csv.gz"), "wb", mtime=0) as zipped:
        import io
        stream = io.TextIOWrapper(zipped, newline="")
        writer = None
        for mode in ("null", "positive", "natural"):
            stage = Counter()
            for rec, arm, c, state, actor, odd in starts:
                world = rec["world"]
                sums = Counter()
                for rep in range(REPS):
                    seed = int(sha(f"UC4P/{world}/{rep}/{mode}".encode())[:16], 16)
                    row = dict(world=world, arm=arm, rep=rep, mode=mode,
                               **observe(state, actor, c, seed, mode))
                    if mode != "natural":
                        for k in ("w_hit", "direct_count", "union_count", "all_count"):
                            assert row[k] == int(mode == "positive"), (world, arm, k)
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=list(row), lineterminator="\n")
                        writer.writeheader()
                    writer.writerow(row)
                    sums.update({k:row[k] for k in METRICS})
                    stage[arm] += 1
                if mode == "natural":
                    result = dict(world=world, n=rec["n"], arm=arm, v_odd=odd,
                                  initial_p=row["initial_p"], **sums)
                    worlds.append(result)
                    if arm != "free":
                        pairs.setdefault(world, {})[arm] = result
            stream.flush()
            assert sum(stage.values()) == REPS * len(starts)
            stages[mode] = dict(stage)
            print(mode, dict(stage), flush=True)
        stream.detach()
    write_csv(out/"UC4P_worlds.csv", worlds)
    tests = {name:contrast(list(pairs.values()), metric, control)
             for name, metric, control in TESTS}
    source_paths = [ROOT/"Documentation/Program/UC4P_protocol.md"] + [
        Path(mod.__file__) for key, mod in sys.modules.items()
        if key.startswith("Tools.") and getattr(mod, "__file__", None)] + [Path(__file__).resolve()]
    proof = dict(searched=len(records), stages=stages, controls_separated=True, tests=tests,
                 sources={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source_paths},
                 evidence={p.name:sha(p.read_bytes()) for p in out.glob("UC4P_*")})
    (out/"UC4P_results.json").write_text(json.dumps(proof, indent=2, sort_keys=True)+"\n")
    print(compact(tests), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
