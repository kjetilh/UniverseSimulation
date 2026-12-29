"""Apply the prospectively specified seed change to frozen UC4Z code in a new tree."""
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
    for name in ("protocol","sampling"):
        f=f"UC4Z_{name}.md"
        shutil.copyfile(ROOT/"Documentation/Program"/f,p/f)
    for name in ("sample","run"):
        f=target/f"Tools/{name}_uc4z.py"
        s=f.read_text()
        if s.count('309070000000')!=1 or s.count('f"z{n}-')!=1:
            raise RuntimeError("Unexpected seed definition")
        s=s.replace("309070000000","309080000000").replace('f"z{n}-','f"q{n}-')
        f.write_text(s)
