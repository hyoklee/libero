# Concept: paper vs data

Running list of verdicts. Data numbers are from
[../bench/libero/results/summary.json](../bench/libero/results/summary.json);
paper numbers name their place in
[../doc/20261217_arjun_knonik_is_all.pdf](../doc/20261217_arjun_knonik_is_all.pdf).

## What the files confirm

| Claim | Paper | Files |
|---|---|---|
| Tasks and demonstrations | 10 × 50 = 500 | 10 × 50 = 500 |
| RGB frames, both cameras | 149,014 (abstract) | 74,507 timesteps × 2 = 149,014 |
| Mean episode length | ≈ 149 | 149.01 |
| Images | two streams, (T, 128, 128, 3) uint8 | the same |
| Proprioception and actions | ee pos/ori (T, 3), joints (T, 7), gripper (T, 2), actions (T, 7), float64 | the same |
| Storage | raw uint8, 6.93 GB | contiguous, no filter; 6.93 GiB |
| Task instructions (Table I) | "Pick up the … and place it in the basket" | the same ten, lower case, in `problem_info` |

The frame count matching to the unit shows the paper used these files.

## Where the files disagree with the paper

- **D-1 Episode lengths.** Section III-A says lengths "vary between 126
  and 248 timesteps". The files have 114 to 254. Five tasks have an episode
  shorter than 126 (T1 119, T2 115, T3 123, T9 114) or longer than 248
  (T4 251, T9 254). Section II-A's "100–250" is also exceeded at the top.
- **D-2 "A hundred timesteps per episode"** (Section I). The mean is 149
  and no episode is shorter than 114.
- **D-3 GB.** "6.93 GB" is 6.93 GiB; in decimal units the corpus is
  7.44 GB. The ratios in Table II do not depend on this if the Knonik
  sizes use the same unit, which the paper does not say.
- **D-4 Fields.** Section III-A does not list `obs/ee_states` (T, 6),
  `robot_states` (T, 9) or the width of `states` (T, 110). Its phrase
  "end-effector position and orientation at (T, 3)" is two datasets.
- **D-5 "∼13 GB decoded"** (Section VII-G). The datasets hold 7.41 GB as
  stored. 13 GB needs a wider type or a second copy in the loader; the
  paper does not say which.

Checked and consistent: "9–24 MB per episode" (the two image streams give
11.2–25.0 MB) and "roughly 700 MB per task" (664–805 MB).

## Where the paper disagrees with itself

- **P-1 Ketchup.** Section VII-B: "Lossless solves it (91.0%/64.5%, mean
  77.75%)". Table VII gives lossless T4 as 11.0% and 47.5% (mean 29.2 in
  Table VI). 91.0/64.5 is lossless on T5 tomato sauce. The paragraph that
  explains the lossy failure rests on the wrong row.
- **P-2 Stalls and first batch.** Section VII-C says for Knonik "stall
  counts are reduced, and time to first batch is shorter". Table IX: stall
  rate 0.004 against 0.000, time to first batch 4.62 s and 4.82 s against
  0.09 s.
- **P-3 Convergence.** Fig. 12's caption says the compressed pipelines
  reach 90% and 95% of peak earlier. Table X says the opposite: 27.8 and
  28.8 epochs uncompressed, 33.5–38.8 for Knonik.
- **P-4 Zarr, "every throughput-side metric".** Section VII-H-d lists GPU
  utilisation 77.4% / 76.1% against Zarr's 78.3% as a Knonik lead. Zarr is
  higher, and its batch fetch (5.5 ms) is faster than Knonik's (14.9 and
  14.1 ms).
- **P-5 Zarr GPU utilisation.** "A lower step/cycle GPU utilisation
  (69.6% vs. 63.4% for HDF5)": 69.6 is higher.
- **P-6 Sizes in Fig. 17.** The bars are labelled 7.00, 2.10, 0.55 and
  7.60; Table II says 6.93, 1.98 and 0.38. Fig. 3 prints "18.0×" inside
  the lossy bar, the text 18.23×.
- **P-7 Task numbering.** Fig. 1 numbers the tasks alphabetically
  (T1 bbq_sauce, T2 butter, …); Table I and every result table use the
  LIBERO order (T1 cream cheese, T2 salad dressing).
- **P-8 "Matches on the rest."** Section VI-C: a Knonik mode beats
  uncompressed on 5 of 10 tasks "and matches the performance on the rest".
  On T3 the best Knonik mode is 9.0 points lower, on T4 9.6, on T5 5.7,
  on T2 2.5.
- **P-9 Compression range.** "12× to 150×" in Section I, "20×–150×" in
  Section VIII; the one measured lossy ratio is 18.23×.
- **P-10 Collapses.** Section VI-D says neither Knonik mode collapses like
  the baseline on T6, T8 and T9. On T9, lossless falls from 89.0% to 27.5%
  (61.5 points) and lossy from 74.5% to 28.5%.

## Limits of the comparison (not contradictions)

- Two seeds; no significance test; standard deviations of 22–34 points
  beside a 9.9-point gap.
- The baseline loader is single-process and the Knonik loader uses four
  workers, so format and parallelism change together. See
  [concept-knonik-results.md](concept-knonik-results.md).
- Knonik is not public, so none of the Knonik numbers can be re-run.

Related: [source-paper.md](source-paper.md),
[source-libero-object-hdf5.md](source-libero-object-hdf5.md).
