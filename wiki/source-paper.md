# Source: the Knonik paper

Arjun P S, "Knonik Is All You Need for Scaffolding Robot Learning",
[../doc/20261217_arjun_knonik_is_all.pdf](../doc/20261217_arjun_knonik_is_all.pdf),
13 pages, from <https://www.knonik.com>. A vendor benchmark: Knonik's
compressed dataset format and dataloader against raw HDF5 with the stock
PyTorch loader. Knonik itself is treated as a black box; no code or data is
released with the paper.

## Setup

| | |
|---|---|
| Dataset | LIBERO-Object: 10 tasks × 50 demonstrations, 128×128, two cameras ([source-libero-object-hdf5.md](source-libero-object-hdf5.md)) |
| Policy | LIBERO's BC-Transformer, one per task, batch 32, 50 epochs, AdamW |
| Modes | uncompressed HDF5, Knonik lossless, Knonik lossy (`ul2`) |
| Seeds | 0 and 47 |
| Runs | 3 modes × 10 tasks × 2 seeds = 60 |
| Evaluation | 20 rollouts every 10 epochs picks the best checkpoint; 200 rollouts post hoc |
| Hardware | one RTX 4070 Ti, 64 GB RAM |

## Claims used as checks

About the data (Sections II-A and III-A, Tables I and II):
- 10 tasks, 50 demonstrations each, 500 in all;
- 149,014 RGB frames across both cameras (abstract), "∼149,000";
- episode lengths between 126 and 248 timesteps, mean ≈ 149;
  "100–250 timesteps" in Section II-A;
- two RGB streams `(T, 128, 128, 3)` uint8; end-effector position and
  orientation `(T, 3)`, joint states `(T, 7)`, gripper states `(T, 2)` and
  actions `(T, 7)`, all float64; rewards, dones and simulator state;
- raw uint8 in HDF5: 9–24 MB per episode, about 700 MB per task, 6.93 GB in
  all.

What the files show is in
[concept-paper-vs-data.md](concept-paper-vs-data.md).

About the results: see
[concept-knonik-results.md](concept-knonik-results.md).

Related: [overview.md](overview.md).
