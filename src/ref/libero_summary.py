#!/usr/bin/env python3
"""Per-task summary of a libero_verify.py JSON, in the paper's T0..T9 order.

usage: libero_summary.py bench/libero/results/verify_cte.json > bench/libero/results/summary.json
"""
import json
import sys

TASKS = ["alphabet_soup", "cream_cheese", "salad_dressing", "bbq_sauce", "ketchup",
         "tomato_sauce", "butter", "milk", "chocolate_pudding", "orange_juice"]
d = json.load(open(sys.argv[1]))
out = {"mode": d["mode"], "totals": d["totals"], "tasks": []}
for i, t in enumerate(TASKS):
    fn = f"pick_up_the_{t}_and_place_it_in_the_basket_demo.hdf5"
    r = d["files"][fn]
    lens = {k.split("/")[1]: v[1][0] for k, v in r["datasets"].items() if k.endswith("/actions")}
    a = r["attrs"]["data"]
    ns = {k.split("/")[1]: int(v["num_samples"]) for k, v in r["attrs"].items() if k != "data"}
    info = json.loads(a["problem_info"])
    out["tasks"].append({
        "id": f"T{i}", "task": t, "file_bytes": r["file_bytes"], "demos": len(lens),
        "timesteps": sum(lens.values()), "len_min": min(lens.values()), "len_max": max(lens.values()),
        "len_mean": round(sum(lens.values()) / len(lens), 1),
        "states_dim": sorted({v[1][1] for k, v in r["datasets"].items() if k.endswith("/states")}),
        "attr_num_demos": int(a["num_demos"]), "attr_total": int(a["total"]),
        "num_samples_match": ns == lens,
        "language_instruction": info.get("language_instruction"),
        "episode_mb_min": round(min(lens.values()) * 2 * 128 * 128 * 3 / 1e6, 1),
        "episode_mb_max": round(max(lens.values()) * 2 * 128 * 128 * 3 / 1e6, 1),
        "attr_keys_data": sorted(a), "attr_keys_demo": sorted(r["attrs"]["data/demo_0"]),
    })
print(json.dumps(out, indent=1))
