#!/bin/bash
# usage: verify.sh [tag]   read every ingested dataset back from CTE and from the
# staged files with h5py, and compare. Writes results/verify_{cte,h5py}[_tag].json.
here=$(cd "$(dirname "$0")" && pwd)
source "$here/clio_env.sh"
s=${1:+_$1}
R=$here/results
V=$here/../../src/ref/libero_verify.py
python3 "$V" --cte -o "$R/verify_cte$s.json" 2>/dev/null | grep -v -E "INFO|SUCCESS" || exit 1
python3 "$V" "$CAE_DATAVERSE_CACHE" -o "$R/verify_h5py$s.json" || exit 1
python3 - "$R/verify_cte$s.json" "$R/verify_h5py$s.json" <<'PY'
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:])
bad = 0
for fn in sorted(set(a["files"]) | set(b["files"])):
    x, y = a["files"].get(fn), b["files"].get(fn)
    if x is None or y is None:
        print("MISSING", fn, "cte" if x is None else "h5py"); bad += 1; continue
    for k in ("datasets", "attrs", "file_bytes"):
        if x[k] != y[k]:
            bad += 1
            if k == "file_bytes":
                print("DIFF", fn, k, x[k], y[k]); continue
            names = [n for n in sorted(set(x[k]) | set(y[k])) if x[k].get(n) != y[k].get(n)]
            print("DIFF", fn, k, len(names), "of", len(set(x[k]) | set(y[k])), "e.g.", names[:3])
            n = names[0]; print("   cte :", str(x[k].get(n))[:300]); print("   h5py:", str(y[k].get(n))[:300])
print("files", len(a["files"]), "vs", len(b["files"]), "| differences:", bad)
PY
