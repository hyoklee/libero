# source me: a Linux clio-core build with CAE http(s) sources, Dataverse-style
# staging and HDF5. Tested with hyoklee/core dev 43eff0930 in WSL2
# (~/clio-core/build, Python from the micromamba env "clio").
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
LIBERO_ROOT=$(cd "$here/../.." && pwd)
# Bulk data and runtime state stay off the repo (and, in WSL, off /mnt/c).
export LIBERO_SCRATCH=${LIBERO_SCRATCH:-$HOME/libero-run}
B=${CLIO_CORE_BIN:-$HOME/clio-core/build/bin}
CLIO_PY_ENV=${CLIO_PY_ENV:-$HOME/micromamba/envs/clio}
mkdir -p "$LIBERO_SCRATCH"
export PATH=$B:$CLIO_PY_ENV/bin:$PATH
export LD_LIBRARY_PATH=$B:$CLIO_PY_ENV/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
export PYTHONPATH=$B:$here${PYTHONPATH:+:$PYTHONPATH}
export CLIO_SERVER_CONF=${CLIO_SERVER_CONF:-$LIBERO_SCRATCH/clio_libero.yaml}
export CAE_DATAVERSE_CACHE=${CAE_DATAVERSE_CACHE:-$LIBERO_SCRATCH/dvcache}
export CAE_HTTP_PART_MB=${CAE_HTTP_PART_MB:-64}
export CAE_HTTP_STREAMS=${CAE_HTTP_STREAMS:-8}
export CAE_HTTP_PROGRESS_S=${CAE_HTTP_PROGRESS_S:-0}
ulimit -c 0
