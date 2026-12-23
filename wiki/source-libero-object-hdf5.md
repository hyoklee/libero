# Source: the LIBERO-Object HDF5 files

**Origin.** Liu et al., "LIBERO: Benchmarking knowledge transfer for
lifelong robot learning", NeurIPS 2023. The files used here are the public
Hugging Face mirror
[yifengzhu-hf/LIBERO-datasets](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets),
folder `libero_object/`. They are not stored in git.

**Size.** 10 files, 7,444,084,034 bytes = 6.93 GiB. This equals the
"6.93 GB" of the paper's Table II, so the paper's baseline is these files
unchanged.

## Per task

From [../bench/libero/results/summary.json](../bench/libero/results/summary.json)
(`../src/ref/libero_summary.py`). The file name is
`pick_up_the_<object>_and_place_it_in_the_basket_demo.hdf5`.

| ID | Object | Bytes | Demos | Timesteps | Episode length min–max | Mean |
|---|---|---|---|---|---|---|
| T0 | alphabet_soup | 780,145,352 | 50 | 7,808 | 136–196 | 156.2 |
| T1 | cream_cheese | 718,919,781 | 50 | 7,194 | 119–187 | 143.9 |
| T2 | salad_dressing | 664,188,039 | 50 | 6,641 | 115–216 | 132.8 |
| T3 | bbq_sauce | 734,212,272 | 50 | 7,348 | 123–222 | 147.0 |
| T4 | ketchup | 804,674,488 | 50 | 8,056 | 135–251 | 161.1 |
| T5 | tomato_sauce | 735,593,408 | 50 | 7,364 | 126–184 | 147.3 |
| T6 | butter | 785,532,626 | 50 | 7,865 | 144–207 | 157.3 |
| T7 | milk | 727,315,202 | 50 | 7,281 | 126–196 | 145.6 |
| T8 | chocolate_pudding | 797,322,420 | 50 | 7,982 | 145–224 | 159.6 |
| T9 | orange_juice | 696,180,446 | 50 | 6,968 | 114–254 | 139.4 |
| | **all** | 7,444,084,034 | 500 | 74,507 | 114–254 | 149.01 |

## Structure

Every file has one group `/data` with 50 groups `demo_0` … `demo_49`, each
holding 12 datasets (T is the episode length):

| Dataset | Type and shape |
|---|---|
| `actions` | float64 (T, 7) |
| `dones`, `rewards` | uint8 (T) |
| `robot_states` | float64 (T, 9) |
| `states` | float64 (T, 110), the simulator state |
| `obs/agentview_rgb`, `obs/eye_in_hand_rgb` | uint8 (T, 128, 128, 3) |
| `obs/ee_pos`, `obs/ee_ori` | float64 (T, 3) |
| `obs/ee_states` | float64 (T, 6) |
| `obs/gripper_states` | float64 (T, 2) |
| `obs/joint_states` | float64 (T, 7) |

- 6,000 datasets in all, 7,412,105,374 bytes of data. All are contiguous
  and uncompressed: no chunking, no filter.
- The two RGB streams are 7,324,336,128 bytes, 98.8% of the data.
- Attributes of `/data`: `bddl_file_name`, `env_args`, `env_name`,
  `macros_image_convention`, `num_demos`, `problem_info`, `tag`, `total`.
  `problem_info` is JSON and holds the `language_instruction`, for example
  "pick up the milk and place it in the basket".
- Attributes of each `demo_N`: `init_state`, `model_file` (the MuJoCo XML,
  about 63 KB) and `num_samples`.
- `num_demos` is 50 and `total` equals the summed episode lengths in every
  file; `num_samples` equals the episode length in all 500 demos.

## In clio-core

After [source-omni.md](source-omni.md): 6,000 dataset tags
`libero/object/<file>/data/demo_N/<dataset>`, 510 group tags carrying an
`attributes` blob, and a 10-row `manifest` blob on `libero/object`.

Related: [concept-paper-vs-data.md](concept-paper-vs-data.md),
[concept-cae-libero-ingest.md](concept-cae-libero-ingest.md).
