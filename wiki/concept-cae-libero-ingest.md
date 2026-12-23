# Concept: CAE ingest of LIBERO-Object from Hugging Face

Tested on 2026-12-22 in WSL2 (Ubuntu 26.04, 20 cores, 15.8 GB RAM) on a
Windows 11 laptop. Timings are one run each, from
[../bench/libero/ingest.sh](../bench/libero/ingest.sh) →
[../bench/libero/results/perf_ingest.jsonl](../bench/libero/results/perf_ingest.jsonl).

## Path

`clio-cae omni/libero_object.omni.yaml`:
1. **Stage:** each https file is fetched like a one-file Dataverse dataset,
   in 64 MB ranged parts on 8 streams.
2. **Assimilate:** the HDF5 assimilator stores every dataset as `chunk_*`
   blobs plus a `description` blob ("tensor<uint8, 137, 128, 128, 3>"), and
   group attributes as JSON in an `attributes` blob.

## Results

| Run | Build | clio-cae | Staging | Assimilation | Manifest rows |
|---|---|---|---|---|---|
| 10 files, 9 not cached, RAM tier | fork `dev` 43eff0930 | 718.3 s | 690 s | 22.7 s | 1 of 10 |
| 10 files, all cached, file tier | fork `sub/dev-hdf5` c09dc9aa8 | 23.5 s | 3 s | 13.6 s | 10 of 10 |

- Staging is the network: 664–805 MB per file in 67–92 s, about 9–10 MB/s
  from Hugging Face, one file after another. The first run shared the VM
  with a compile and is an upper bound.
- The files are contiguous and uncompressed, so
  `feat/cae-hdf5-parallel-inflate` has nothing to do here.
- **Verification** ([../bench/libero/verify.sh](../bench/libero/verify.sh)):
  with c09dc9aa8, all 6,000 datasets (dtype, shape, SHA-256) and the
  attributes of all 510 groups read from CTE equal h5py's reading of the
  staged files: 0 differences. Reading everything back took 24.4 s from
  CTE and 10.8 s with h5py from a warm page cache.

## Findings about clio-core

1. **Manifest of a shared prefix (43eff0930).** After ten transfers to
   `libero/object`, the `manifest` blob held only the last file's row,
   followed by 15 leftover bytes of a longer earlier manifest
   (`sket_demo.hdf5\n`). `fix/cae-manifest-merge`, in `sub/dev-hdf5`, gives
   all 10 rows. It is not upstream.
2. **Group attributes (43eff0930).** The datasets were byte-identical, but
   no group attribute reached CTE, so the language instruction, `env_args`,
   `num_samples` and `model_file` were lost. Commit 43ab3a883 (in
   `sub/dev-hdf5` and the current fork `dev`) stores them.
3. **RAM tier memory.** With a `ram` tier the runtime's resident memory
   reached 14.5 GB for 6.93 GiB of data, about twice the data, and the VM
   went into swap. With a `file` tier it stayed at 0.5 GB and the tier file
   is 7.5 GB. [../bench/libero/clio_libero.yaml](../bench/libero/clio_libero.yaml)
   therefore uses a file tier.
4. **`clio-cae` and completion.** It prints "assimilation is
   ASYNCHRONOUS", but in both runs every dataset was present when it
   returned.
5. **Windows.** The Release build in `C:\src\clio-core.dev\build` (branch
   `meg/dev-hdf5` with an uncommitted port of the Dataverse engine to
   Windows) has no `clio_cae_core_runtime.dll`:
   `dataverse_fetch.cc` uses `http_detail::ProcessId`, which does not exist
   there, so the module does not compile and `clio_run start` fails with
   "ChiMod 'clio_cae_core' not found". The working tree was left as found.
   Fork `dev` has the finished port (64c3251bd); it was not built or tested
   on Windows here.
6. **Runtime warnings.** The runtime log has hundreds of "worker STALLED /
   RESCUE" lines during staging, as in
   [sub](https://github.com/hyoklee/sub): the blocking download runs on a
   runtime worker.

## Builds

| Build | Where | Used for |
|---|---|---|
| fork `dev` 43eff0930 (2026-12-01) | `~/clio-core/build` | first runs; findings 1–3 |
| fork `sub/dev-hdf5` c09dc9aa8 | `~/libero-run/build-sub`, made by [../bench/libero/build_clio.sh](../bench/libero/build_clio.sh) from a clone | the verified run |

Related: [source-omni.md](source-omni.md),
[source-libero-object-hdf5.md](source-libero-object-hdf5.md).
