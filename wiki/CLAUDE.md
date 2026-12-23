# LIBERO-Object Wiki — Schema

This wiki documents the LIBERO-Object HDF5 demonstrations (Liu et al.,
"LIBERO: Benchmarking knowledge transfer for lifelong robot learning",
NeurIPS 2023) as used by "Knonik Is All You Need for Scaffolding Robot
Learning" (Arjun P S, `../doc/20261217_arjun_knonik_is_all.pdf`). It covers
three things:
- what the paper claims, and where it contradicts itself;
- what the HDF5 files hold against those claims;
- how the files are ingested into clio-core with CAE.

The pattern is [../llm-wiki.md](../llm-wiki.md), as in
[sub](https://github.com/hyoklee/sub),
[well](https://github.com/hyoklee/well) and
[jerk](https://github.com/hyoklee/jerk). The LLM maintains every file under
`wiki/`. Raw sources are never modified: the paper in `../doc/` and the
Hugging Face files, which are not stored in git.

## Directory layout

```
wiki/
  CLAUDE.md              ← this file (schema)
  index.md               ← catalog of all wiki pages
  log.md                 ← append-only event log, newest first
  overview.md            ← high-level synthesis
  source-*.md            ← one page per raw source (paper, HDF5 files, OMNI)
  concept-*.md           ← reusable concept / entity pages
```

Papers and long reports live in `../doc/`, with a `YYYYMMDD_` prefix. Code
lives in `../src/` and `../bench/`, and OMNI files in `../omni/`. Bulk data
and runtime state live in `$LIBERO_SCRATCH` (default `~/libero-run` inside
WSL), never in the repo.

## Page conventions

- GitHub-flavored markdown. Prose cross-references use `[[page-name]]`;
  actual links use `[text](file.md)`.
- A source page lists: origin (URL or path), size, structure, key fields, and
  the clio-core tags it becomes.
- A concept page lists: definition, where it appears, numbers with their
  source, and related concepts.
- Every number about the data is reproducible. Name the script and the JSON
  it came from:
  - `../src/ref/libero_verify.py` → `../bench/libero/results/verify_*.json`;
  - `../bench/libero/ingest.sh` → `../bench/libero/results/perf_ingest.jsonl`.
- A number quoted from the paper names its table, figure or section.
- When a claim contradicts the paper, or the paper contradicts itself, say
  so on the page and in [concept-paper-vs-data.md](concept-paper-vs-data.md).

## Workflows

### Ingest a new source (another LIBERO suite, a new paper)
1. Extend `../omni/make_omni.py` (or add an OMNI file in `../omni/`).
2. Start the runtime with `../bench/libero/clio_run.sh`.
3. Run `../bench/libero/ingest.sh <omni> <label>`.
4. Run `../bench/libero/verify.sh`; it must report 0 differences.
5. Write `source-<name>.md`, update the affected `concept-*.md` pages and
   `index.md`, and append to `log.md`.

### Answer a query
1. Read `index.md`, then the pages it points to.
2. If the answer is new and durable, file it on a concept page and log it.

### Lint
- Orphan pages (no inbound link from `index.md` or another page).
- Numbers that disagree between pages and the results JSON.
- Fork branches noted here that have since been merged upstream.
