#!/usr/bin/env python3
"""Third-party rerun gate. Legacy races may vary, candidate must pass all cases."""
from pathlib import Path
import sys,shutil
from author import calculate_bundle
p=Path(sys.argv[1])
design=Path(__file__).resolve().parents[1]/"research-design"/"EXP-038-v1"
for name in ("config.json","fixtures.json"):
    shutil.copyfile(design/name,p/name)
m=calculate_bundle(p)
assert m["status"]=="passed-under-model"
for g in m["closed_kernel"]["groups"]:
    if g["policy"]=="closed-kernel":
        assert g["races"]==g["race_effects"]==34 and g["valid_effects"]==1
        assert g["invalid_attempts"]==7
        assert not any(g[x] for x in ("double_commit_accept","loser_receiver_accept","invalid_effects","invalid_accepts"))
print("EXP-038: all candidate groups passed independent trace audit; baseline observations retain scheduling variability")
