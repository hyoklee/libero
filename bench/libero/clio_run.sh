#!/bin/bash
# usage: clio_run.sh   (re)start the private LIBERO runtime (port 9816) and wait for it
# Stops only the runtime this script started before (its pid file).
here=$(cd "$(dirname "$0")" && pwd)
source "$here/clio_env.sh"
log=${LIBERO_RUNTIME_LOG:-$LIBERO_SCRATCH/runtime.log}
pidf=$LIBERO_SCRATCH/runtime.pid
if [ -f "$pidf" ] && kill -0 "$(cat "$pidf")" 2>/dev/null; then
  kill "$(cat "$pidf")"
  timeout 120 bash -c "while kill -0 $(cat "$pidf") 2>/dev/null; do sleep 1; done"
fi
sed "s#@LIBERO_SCRATCH@#$LIBERO_SCRATCH#" "$here/clio_libero.yaml" > "$LIBERO_SCRATCH/clio_libero.yaml"
rm -f "$LIBERO_SCRATCH"/cte_tier.dat*
CTP_LOG_LEVEL=${CTP_LOG_LEVEL:-info} nohup clio_run start > "$log" 2>&1 &
echo $! > "$pidf"
timeout 120 bash -c "until grep -q -E 'dashboard listening|Successfully created pool cte_main' '$log'; do sleep 1; done"
echo "runtime pid $(cat "$pidf") log $log"
