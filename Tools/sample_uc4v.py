"""Select matched UC4V starts without observing continuations."""
from collections import Counter
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc4t import select
from Tools.uc4u_observe import compact, classify, sha


def seed(w, label):
    return int(sha(f"UC4V/{w}/{label}".encode())[:16],16)


def starts(batch):
    for n in (32,64):
        for i in range(6100+2560*batch,8660+2560*batch):
            r=select(n,i)
            if "state" in r:
                m,_=classify(r)
                opts=sorted(set(m["fav"]) & set(m["matched"]))
                r["options"]=opts
                if opts:
                    r["chosen"]=random.Random(seed(r["world"],"pick")).choice(opts)
            yield r


if __name__=="__main__":
    assert __debug__
    d=Path(sys.argv[1])
    d.mkdir(exist_ok=False)
    for batch in (0,1):
        counts=Counter()
        with (d/f"UC4V_{batch}_starts.jsonl").open("x") as f:
            for r in starts(batch):
                f.write(compact(r)+"\n")
                counts["screened"]+=1
                counts["departures"]+=int("state" in r)
                counts[r["n"]]+=int("chosen" in r)
        print(batch,counts,flush=True)
