"""Independently recount arrivals and uninterrupted links in the unforced sample."""
from pathlib import Path
import gzip, json, sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collections import Counter
from Tools.sample_uc5a import initialize, law, sha
from Tools.verify_uc4x import edge

def check(d):
    obs = json.loads((d / 'UC5A_natural.json').read_bytes())
    assert sha((d / 'UC5A_natural.jsonl.gz').read_bytes()) == obs['paths']
    assert sha(Path('Tools/observe_uc5a.py').read_bytes()) == obs['code']
    counts = {}
    seen = set()
    for r in map(json.loads, gzip.open(d / 'UC5A_natural.jsonl.gz', 'rt')):
        n = r['n']
        assert n in (32, 64) and 0 <= r['i'] < 1024 and (r['seed'] == 309140000000 + 100000 * n + r['i']) and (r['seed'] not in seen)
        seen.add(r['seed'])
        c = counts.setdefault(str(n), Counter())
        c['worlds'] += 1
        if 'cut' not in r:
            continue
        c['qualified'] += 1
        h, _, _ = initialize(dict(n=n, units=n // 4, seed=r['seed'], role='candidate'))
        E = set(law.edge_set(h))
        u, v, b, j = (r['u'], r['v'], r['b'], r['actor'])
        alive = False
        first = {}
        for idx, (l, k, a, t, p) in enumerate(r['events']):
            assert h.units[l] == a
            if idx > r['cut'] and t == u and (l != j) and (r['units'][l] != u) and (l not in first):
                first[l] = dict(receiver=l, step=idx - r['cut'], inherit=alive and a == b)
            if k == 'bud':
                assert t == h.next_node_id
                E.update([edge(t, p), edge(t, a)])
                h.units[l] = t
                h.next_node_id += 1
            else:
                assert edge(a, t) in E
                if k in ('cut', 'collapse'):
                    E.remove(edge(a, t))
                if k in ('slide', 'collapse'):
                    E.remove(edge(a, p))
                if k == 'slide':
                    E.add(edge(t, p))
                h.units[l] = t
            if idx == r['slide']:
                assert (l, k, a, t, p) == (j, 'slide', v, u, b)
                alive = True
            if r['slide'] < idx < r['cut']:
                assert l != j and edge(u, v) in E
            alive &= edge(u, b) in E
            if idx == r['cut']:
                assert alive and h.units == r['units'] and ((l, k, a, t) == (j, 'cut', u, v))
        assert r['arrivals'] == list(first.values())
        c['arrival'] += bool(first)
        c['inherit'] += any((a['inherit'] for a in first.values()))
    assert counts == obs['counts'] and len(seen) == 2048
    print(counts)
if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check(Path(__file__).resolve().parents[1] / 'Documentation/Program')
