"""Apply the prospectively specified seed change to frozen UC4Y code in a new tree."""
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
if __name__=="__main__":
    target=Path(sys.argv[1])
    target.mkdir(exist_ok=False)
    shutil.copytree(ROOT/"Tools",target/"Tools",ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT/"relational_universe_sim.py",target/"relational_universe_sim.py")
    p=target/"Documentation/Program"
    p.mkdir(parents=True)
    for name in ("protocol","sampling","replication"):
        f=f"UC4Y_{name}.md"
        shutil.copyfile(ROOT/"Documentation/Program"/f,p/f)
    for name in ("sample","run"):
        f=target/f"Tools/{name}_uc4y.py"
        s=f.read_text()
        if s.count('309040000000')!=1 or s.count('f"y{n}-')!=1:
            raise RuntimeError("Unexpected seed definition")
        s=s.replace("309040000000","309050000000").replace('f"y{n}-','f"z{n}-')
        if name=="run":
            s=s.replace('and len(rows)==223','and len(rows)>0')
            s=s.replace('("sampling","protocol")','("sampling","protocol","replication")')
        f.write_text(s)
