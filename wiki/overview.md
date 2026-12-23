# Overview

**The dataset.** LIBERO-Object is ten HDF5 files, one per pick-and-place
task, 50 teleoperated demonstrations each: 500 episodes, 74,507 timesteps,
two 128×128 RGB cameras plus robot state and actions, 6.93 GiB, stored
contiguous and uncompressed. See
[source-libero-object-hdf5.md](source-libero-object-hdf5.md).

**The paper.** "Knonik Is All You Need for Scaffolding Robot Learning"
uses these files as the raw-HDF5 baseline against Knonik's compressed
format and loader, and reports better policies from the lossless mode
(64.25% against 54.35% mean success) at 3.51× less storage. See
[source-paper.md](source-paper.md) and
[concept-knonik-results.md](concept-knonik-results.md).

**Into clio-core.** [../omni/libero_object.omni.yaml](../omni/libero_object.omni.yaml)
ingests the ten files straight from Hugging Face with `clio-cae`. With
fork branch `sub/dev-hdf5`, all 6,000 datasets and the attributes of all
510 groups read back from CTE identical to h5py. Staging took about 11.5
minutes at 9–10 MB/s; assimilation of the staged files takes 14–23 s. See
[source-omni.md](source-omni.md) and
[concept-cae-libero-ingest.md](concept-cae-libero-ingest.md).

**What the test found in clio-core.**
- The older fork `dev` build (43eff0930) kept one manifest row of ten and
  dropped every group attribute, including the language instruction.
- A RAM tier cost about twice the data in runtime memory; a file tier
  0.5 GB.
- The Windows build in `C:\src\clio-core.dev` cannot run CAE: its
  Dataverse port is unfinished and the CAE runtime module does not compile.

**What the data says about the paper**
([concept-paper-vs-data.md](concept-paper-vs-data.md)).
- Confirmed: 500 demonstrations, 149,014 RGB frames, mean length 149, the
  field types, 6.93 (GiB).
- Not confirmed: episode lengths are 114–254, not 126–248.
- Ten internal contradictions, the most important being the ketchup
  paragraph, which quotes the tomato-sauce row.

**Not done.**
- No performance comparison of training or analysis with and without
  clio-core.
- No test on native Windows.
- Only LIBERO-Object; the mirror also has `libero_spatial`, `libero_goal`,
  `libero_10` and `libero_90`.
