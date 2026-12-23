#!/bin/bash
# usage: build_clio.sh [ref]   build a second clio-core beside the main checkout
# Clones ~/clio-core at a fork ref (default fork/sub/dev-hdf5: dev + manifest
# merge, OMNI prefetch, resolve-once, parallel inflate) into
# $LIBERO_SCRATCH/core-src and builds $LIBERO_SCRATCH/build-sub with the
# micromamba env "clio". Use it with CLIO_CORE_BIN=$LIBERO_SCRATCH/build-sub/bin.
set -e
S=${LIBERO_SCRATCH:-$HOME/libero-run}
E=${CLIO_PY_ENV:-$HOME/micromamba/envs/clio}
ref=${1:-fork/sub/dev-hdf5}
mkdir -p "$S"
if [ ! -d "$S/core-src" ]; then
  git clone -q --no-checkout "$HOME/clio-core" "$S/core-src"
  git -C "$S/core-src" fetch -q "$HOME/clio-core" "refs/remotes/$ref"
  git -C "$S/core-src" checkout -q -b libero-build FETCH_HEAD
fi
git -C "$S/core-src" log -1 --format='source %h %ci %s'
export PATH=$E/bin:$PATH
cmake -S "$S/core-src" -B "$S/build-sub" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$E" -DCMAKE_C_COMPILER="$E/bin/cc" -DCMAKE_CXX_COMPILER="$E/bin/c++" \
  -DCLIO_CORE_ENABLE_HDF5=ON -DCLIO_CORE_ENABLE_PYTHON=ON -DCLIO_CORE_ENABLE_CEE=OFF \
  -DCLIO_CORE_ENABLE_TESTS=OFF -DCLIO_CORE_ENABLE_BENCHMARKS=OFF \
  -DPython3_EXECUTABLE="$E/bin/python3" > "$S/build-sub.cmake.log" 2>&1
cmake --build "$S/build-sub" -j "${JOBS:-6}" > "$S/build-sub.log" 2>&1
ls -la "$S/build-sub/bin/clio-cae" "$S/build-sub/bin/libclio_cae_core_runtime.so"
