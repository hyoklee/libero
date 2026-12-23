#!/bin/bash
# usage: ingest.sh <omni file> [label]   time one clio-cae run and wait for the manifest
# Appends a JSON line to results/perf_ingest.jsonl.
here=$(cd "$(dirname "$0")" && pwd)
source "$here/clio_env.sh"
omni=$1; label=${2:-run}
want=$(grep -c 'src:' "$omni")
log=${LIBERO_RUNTIME_LOG:-$LIBERO_SCRATCH/runtime.log}
l0=$(wc -l < "$log")
cached=$(find "$CAE_DATAVERSE_CACHE" -name '*_demo.hdf5' -type f 2>/dev/null | wc -l)
t0=$(date +%s.%N)
clio-cae "$omni" > "$LIBERO_SCRATCH/cae_$label.log" 2>&1; rc=$?
t1=$(date +%s.%N)
new() { tail -n +$((l0 + 1)) "$log" | sed 's/\x1b\[[0-9;]*m//g'; }
staged=$(new | grep -o 'staged [0-9]* objects ([0-9]* bytes).*in [0-9.]* s' | awk '{s+=$(NF-1)} END{print s+0}')
assim=$(new | grep -o 'assimilate [0-9.]* ms' | awk '{s+=$2} END{printf "%.1f", s/1000}')
ds=$(new | grep -o 'assimilated [0-9]* dataset' | awk '{s+=$2} END{print s+0}')
rows=$(cd "$here" && python3 -c "import cte_read as c; print(len(c.manifest()))" 2>/dev/null | tail -1)
build=$(git -C "$(dirname "$(readlink -f "$(command -v clio-cae)")")/../.." log -1 --format=%h 2>/dev/null || git -C "$LIBERO_SCRATCH/core-src" log -1 --format=%h)
printf '{"label":"%s","omni":"%s","build":"%s","rc":%d,"transfers":%d,"files_cached_before":%d,"clio_cae_s":%.1f,"stage_s":%s,"assimilate_s":%s,"datasets":%s,"manifest_rows":%s,"streams":%s}\n' \
  "$label" "$(basename "$omni")" "$build" $rc $want $cached "$(echo "$t1 - $t0" | bc)" "$staged" "$assim" "$ds" "${rows:-0}" "$CAE_HTTP_STREAMS" | tee -a "$here/results/perf_ingest.jsonl"
