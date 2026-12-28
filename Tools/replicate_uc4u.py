"""Fresh first departures. Share UC4U protocol, law, calibration and estimators."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Tools.run_uc4t import select
from Tools.run_uc4u import run, PROGRAM
from Tools.uc4u_observe import compact


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    d=Path(sys.argv[1])
    d.mkdir(exist_ok=False)
    f=d/"UC4U_rep_starts.jsonl"
    with f.open("w") as out:
        for n in (32,64):
            for i in range(3500,6060):
                out.write(compact(select(n,i))+"\n")
    print("screened 5120",flush=True)
    run(d,f)
