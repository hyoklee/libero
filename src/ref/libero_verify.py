#!/usr/bin/env python3
"""Check the LIBERO-Object HDF5 files against the paper, from the files or from clio-core.

usage: libero_verify.py <dir with *_demo.hdf5> [-o out.json]     (h5py)
       libero_verify.py --cte [-o out.json]                      (clio-core CTE)
Both modes write the same JSON: per file, every dataset's dtype, shape and
sha256, the attributes of /data and of each demo, and the corpus totals the
paper states (doc/20261217_arjun_knonik_is_all.pdf, Section III-A). The two
JSONs must be identical apart from "mode", "seconds" and "file_bytes".
"""
import glob
import hashlib
import json
import os
import sys
import time


def norm(v):
    """An attribute value in a form both modes agree on."""
    if isinstance(v, bytes):
        v = v.decode("utf-8", "replace")
    if hasattr(v, "tolist"):
        v = v.tolist()
    if isinstance(v, str):  # long XML and BDDL texts: keep a digest
        return v if len(v) <= 200 else {"len": len(v), "sha256": hashlib.sha256(v.encode()).hexdigest()}
    if isinstance(v, float) and v == int(v):
        return int(v)
    return v


def from_h5(d):
    import h5py
    out = {}
    for p in sorted(q for q in glob.glob(os.path.join(d, "**", "*_demo.hdf5"), recursive=True) if os.path.isfile(q)):
        f = h5py.File(p, "r")
        rec = {"file_bytes": os.path.getsize(p), "datasets": {}, "attrs": {}, "layout": {}}

        def visit(name, obj):
            if isinstance(obj, h5py.Dataset):
                rec["datasets"][name] = [str(obj.dtype), list(obj.shape),
                                         hashlib.sha256(obj[()].tobytes()).hexdigest()]
                key = f"{obj.chunks is not None}/{obj.compression}"
                rec["layout"][key] = rec["layout"].get(key, 0) + 1
            if len(obj.attrs):
                rec["attrs"][name] = {k: norm(v) for k, v in sorted(obj.attrs.items())}

        f.visititems(visit)
        out[os.path.basename(p)] = rec
    return out


def from_cte():
    import cte_read as c
    out = {}
    for row in c.manifest():
        fn = row["tag"].rsplit("/", 1)[-1]
        rec = {"file_bytes": row["size"], "datasets": {}, "attrs": {}}
        base = c.file_tag(fn)
        for t in sorted(c.tags(c.re.escape(base) + "/.*")):
            name = t[len(base) + 1:]
            b = c.blobs(t)
            if "description" in b:
                a = c.read_array(t)
                rec["datasets"][name] = [str(a.dtype), list(a.shape), hashlib.sha256(a.tobytes()).hexdigest()]
            at = c.attributes(t)
            if at:
                rec["attrs"][name] = {k: norm(v) for k, v in sorted(at.items())}
        out[fn] = rec
    return out


def totals(files):
    lens, nbytes, kinds = [], 0, {}
    for rec in files.values():
        for name, (dt, shp, _) in rec["datasets"].items():
            leaf = name.split("/", 2)[2]
            kinds[leaf] = f"{dt} (T, {', '.join(map(str, shp[1:]))})" if len(shp) > 1 else f"{dt} (T)"
            n = 1
            for s in shp:
                n *= s
            nbytes += n * {"uint8": 1, "float64": 8, "float32": 4, "int64": 8}.get(dt, 0)
            if leaf == "actions":
                lens.append(shp[0])
    return {"files": len(files), "demos": len(lens), "timesteps": sum(lens),
            "rgb_frames_both_cameras": 2 * sum(lens),
            "episode_len_min": min(lens), "episode_len_max": max(lens),
            "episode_len_mean": round(sum(lens) / len(lens), 2),
            "dataset_bytes": nbytes, "file_bytes": sum(r["file_bytes"] for r in files.values()),
            "datasets": sum(len(r["datasets"]) for r in files.values()), "fields": kinds}


if __name__ == "__main__":
    args = sys.argv[1:]
    out = args[args.index("-o") + 1] if "-o" in args else None
    t0 = time.time()
    mode = "cte" if args[0] == "--cte" else "h5py"
    files = from_cte() if mode == "cte" else from_h5(args[0])
    res = {"mode": mode, "seconds": round(time.time() - t0, 2), "totals": totals(files), "files": files}
    text = json.dumps(res, indent=1, sort_keys=True)
    if out:
        open(out, "w").write(text + "\n")
    print(json.dumps({k: res[k] for k in ("mode", "seconds", "totals")}, indent=1))
