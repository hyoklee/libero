# Concept: what the paper reports

All numbers are from
[../doc/20261217_arjun_knonik_is_all.pdf](../doc/20261217_arjun_knonik_is_all.pdf).
None can be reproduced here: Knonik's format and loader are not public. The
arithmetic of the tables was re-done by hand from Table VII; see the checks
at the end.

## Policy quality (Tables IV, VI, VII; best checkpoint, 200 rollouts)

| Mode | Size | Mean success | Std over 20 cells | Mean cross-seed Δ | Max Δ |
|---|---|---|---|---|---|
| Uncompressed HDF5 | 6.93 GB | 54.35% | 34.48 | 37.7 pp | 90.5 pp |
| Knonik lossless | 1.98 GB (3.51×) | 64.25% | 22.17 | 25.2 pp | 61.5 pp |
| Knonik lossy | 0.38 GB (18.23×) | 54.83% | 25.43 | 24.6 pp | 46.0 pp |

- Lossless wins by +9.9 pp on frames that are bit-identical to the
  baseline. The paper credits the loader (shuffle, windowing, prefetch),
  as a hypothesis, not a finding (Section VII-F).
- Per task (Table VI): uncompressed wins T1–T5, lossless wins T6 butter,
  T7 milk and T9 orange juice, lossy wins T0 and T8.
- Lossy fails on T4 ketchup (0.0% and 16.5%).
- With two seeds and a standard deviation of 22–34 points over 20 cells, a
  10-point gap in the mean is weak evidence. The paper reports no
  significance test.

## Pipeline efficiency (Table IX, mean over tasks and seeds)

| Metric | Uncompressed | Lossless | Lossy |
|---|---|---|---|
| Throughput (samples/s) | 102.9 | 119.6 | 118.2 |
| Wall time (min) | 56.9 | 48.9 | 49.5 |
| GPU util, step/(step+gap) (%) | 62.9 | 74.8 | 74.2 |
| Batch fetch mean (ms) | 67.53 | 23.80 | 24.25 |
| Inter-step gap mean (ms) | 108.62 | 63.30 | 65.43 |
| Stall rate | 0.000 | 0.004 | 0.004 |
| Time to first batch (s) | 0.09 | 4.62 | 4.82 |
| Peak RAM (GB) | 10.80 | 16.64 | 16.59 |

The comparison is not format against format: the baseline runs the stock
single-process PyTorch loader, the Knonik modes run four workers with
parallel prefetch (the legends of Figs. 15–17 say "0 workers" and
"4 workers").

## Zarr (Table XII; T2, seed 0 only)

- Uncompressed Zarr is 7.60 GB, larger than the HDF5.
- With the single-process loader Zarr is slower than HDF5 (87.6 vs 104.7
  samples/s).
- With the same four-worker prefetch as Knonik it reaches 118.9 samples/s,
  against 123.1 and 120.8 for Knonik. Most of the throughput gap is the
  loader's parallelism, not the format.

## Arithmetic checks (from Table VII)

- Table IV's means over the 20 cells: 54.35, 64.25, 54.83. They match.
- Table VIII's mean and max cross-seed deltas: 37.7 / 90.5, 25.2 / 61.5,
  24.55 / 46.0. They match.
- Table II's ratios: 6.93 / 1.98 = 3.50, 6.93 / 0.38 = 18.24. They match.

The paper's internal contradictions are listed in
[concept-paper-vs-data.md](concept-paper-vs-data.md).

Related: [source-paper.md](source-paper.md), [overview.md](overview.md).
