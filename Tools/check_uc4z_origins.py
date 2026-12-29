"""Recount post-hoc route origins by replay and intersection of surviving edge sets."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gzip, json
from Tools.run_uc4z import pair, ARMS
from Tools.sample_uc4z import law
from Tools.uc4y_walk import edge
from collections import Counter

def check_origins(d, prefix, audit, sample):
    states = {r['world']: pair(r) for r in map(json.loads, gzip.open(d / (prefix + 'starts.jsonl.gz'), 'rt')) if 'state' in r}
    totals = {arm: Counter() for arm in ARMS}
    for row in map(json.loads, gzip.open(d / (prefix + 'paths.jsonl.gz'), 'rt')):
        if row['goal'] is not None:
            continue
        w = row['world']
        W = audit['witnesses'][w]['w']
        for arm, start, traj in zip(ARMS, states[w], row['paths']):
            if len(traj) < 2 or traj[1]['stop'] != 'hit':
                continue
            orig = set(law.edge_set(start))
            current = law.clone_state(start)
            labels = []
            for z in traj[:2]:
                j = z['actor']
                used = []
                for i, kind, u, v, c in z['events']:
                    assert current.units[i] == u
                    if i == j:
                        used.append(edge(u, v) in orig)
                    if kind == 'bud':
                        law.apply_event(current, i, kind, c)
                    else:
                        law.apply_event(current, i, kind, v, c)
                    orig.intersection_update(law.edge_set(current))
                if z['forced']:
                    law.apply_event(current, j, 'cut', z['route'][-2])
                    orig.intersection_update(law.edge_set(current))
                labels.append(0 if W in z['route'] else 2 if all(used[-len(z['route']) + 1:]) else 1)
            totals[arm][['two_W', 'two_changed', 'two_old'][max(labels)]] += 1
    for arm, t in totals.items():
        assert all((sample['routes'][arm][k] == v for k, v in t.items())) and sum(t.values()) == sample['all'][arm]['hit2']
    return totals


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    d = Path(__file__).resolve().parents[1] / 'Documentation/Program'
    a = json.loads((d / 'UC4Z_analysis.json').read_bytes())
    for prefix, sample in zip(('UC4Z_', 'UC4Z_rep_'), a['samples']):
        audit = json.loads((d / (prefix + 'audit.json')).read_bytes())
        print(prefix, check_origins(d, prefix, audit, sample))
