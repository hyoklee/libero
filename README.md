# libero

LIBERO-Object robot demonstrations in clio-core.

This is an LLM wiki for the **LIBERO-Object HDF5 dataset**:
- the paper: Arjun P S, "Knonik Is All You Need for Scaffolding Robot
  Learning" ([doc/20261217_arjun_knonik_is_all.pdf](doc/20261217_arjun_knonik_is_all.pdf)),
  which uses the raw HDF5 files as its baseline;
- the data: ten HDF5 files, 6.93 GiB, from the Hugging Face dataset
  [yifengzhu-hf/LIBERO-datasets](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets)
  (`libero_object/`).

It follows the [LLM wiki pattern](llm-wiki.md) used by
[sub](https://github.com/hyoklee/sub), [well](https://github.com/hyoklee/well)
and [jerk](https://github.com/hyoklee/jerk). Start at
[wiki/index.md](wiki/index.md).

## Results

- **Ingest** ([wiki/concept-cae-libero-ingest.md](wiki/concept-cae-libero-ingest.md)).
  - With hyoklee/core `sub/dev-hdf5`, all 6,000 datasets and the attributes
    of all 510 groups read back from clio-core identical to h5py.
  - Ten staged files ingest in 23.5 s; staging from Hugging Face took about
    11.5 minutes at 9–10 MB/s. One run each, in WSL2.
  - An older fork `dev` build kept 1 of 10 manifest rows and no group
    attribute. A RAM tier cost about twice the data in runtime memory.
  - The Windows build in `C:\src\clio-core.dev` could not run CAE.
- **Paper vs data** ([wiki/concept-paper-vs-data.md](wiki/concept-paper-vs-data.md)).
  - **Confirmed:** 500 demonstrations, 149,014 RGB frames, mean length 149,
    field types, 6.93 (GiB).
  - **Not confirmed:** episode lengths are 114–254, not 126–248.
  - **Ten internal contradictions** in the paper, among them the ketchup
    paragraph quoting the tomato-sauce row.

## Layout

| Path | What |
|---|---|
| `wiki/` | the LLM-maintained wiki ([schema](wiki/CLAUDE.md)) |
| `doc/` | the paper |
| `omni/make_omni.py`, `omni/libero_object.omni.yaml` | clio-core CAE OMNI: the ten Hugging Face files → `iowarp::libero/object` |
| `omni/libero_object_t2.omni.yaml` | the same for one task (salad dressing, 664 MB), a quick test |
| `src/ref/libero_verify.py` | every dataset and attribute, from the files (`<dir>`) or from clio-core (`--cte`) |
| `bench/libero/` | runtime config, `cte_read.py`, ingest and verify scripts, results |

## Reproduce

In WSL or Linux, with a clio-core build that has CAE, HDF5 and Python:

```bash
bench/libero/build_clio.sh                    # optional: fork branch sub/dev-hdf5 beside ~/clio-core
export CLIO_CORE_BIN=~/libero-run/build-sub/bin
bench/libero/clio_run.sh                      # private runtime, port 9816
bench/libero/ingest.sh omni/libero_object.omni.yaml all
bench/libero/verify.sh                        # CTE against h5py: 0 differences
```
