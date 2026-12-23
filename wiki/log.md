# Log (newest first)

## 2026-12-22 — slides
- A deck of the findings was made as a Claude artifact,
  "LIBERO-Object in clio-core: findings". It is not stored in the repo.

## 2026-12-22 — ingest verified with `sub/dev-hdf5`
- Built hyoklee/core `sub/dev-hdf5` (c09dc9aa8) beside the main checkout
  with `bench/libero/build_clio.sh`.
- Switched the CTE tier from RAM to a file: the RAM tier had pushed the
  runtime to 14.5 GB resident for 6.93 GiB of data.
- `ingest.sh` of the ten staged files: 23.5 s, 6,000 datasets, 10 manifest
  rows. `verify.sh`: 0 differences from h5py over all datasets and
  attributes.
- Episode lengths are 114–254, not the paper's 126–248 (D-1). See
  [concept-paper-vs-data.md](concept-paper-vs-data.md).

## 2026-12-22 — first ingest, older build
- One task (`libero_object_t2.omni.yaml`, 664 MB): staged in 67 s,
  assimilated in 1.1 s, 600 datasets identical to h5py. No group attribute
  arrived.
- All ten files with fork `dev` 43eff0930: 718 s, of which 690 s staging.
  The manifest held one row of ten. See
  [concept-cae-libero-ingest.md](concept-cae-libero-ingest.md).

## 2026-12-22 — setup
- Repo turned into an LLM wiki following
  [sub](https://github.com/hyoklee/sub).
- Read the paper; found the Hugging Face mirror of LIBERO and that its
  `libero_object/` folder is 7,444,084,034 bytes, the paper's 6.93 GB.
- Wrote `omni/make_omni.py` and the two OMNI files.
- The Windows build in `C:\src\clio-core.dev\build` has no CAE runtime
  module (unfinished Dataverse port), so the test moved to WSL2.
