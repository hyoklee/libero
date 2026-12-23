"""Read the LIBERO-Object demonstrations out of clio-core (CTE).

`clio-cae omni/libero_object.omni.yaml` range-read the ten per-task HDF5 files
from Hugging Face and ingested them under the tag prefix "libero/object":
  libero/object                         blob "manifest": one line per file
                                        (path, size, file_id, member, tag)
  libero/object/<f>/data                blob "attributes": the attributes of
                                        the HDF5 group /data as JSON
                                        (num_demos, total, problem_info, ...)
  libero/object/<f>/data/demo_N         blob "attributes" (num_samples, ...)
  libero/object/<f>/data/demo_N/<path>  an HDF5 dataset: actions, dones,
                                        rewards, robot_states, states,
                                        obs/agentview_rgb, obs/eye_in_hand_rgb,
                                        obs/ee_pos, ... read_array(tag) gives
                                        a numpy array; blob "description"
                                        holds "tensor<dtype, dims...>"
<f> is task_file("salad_dressing"); demo_tag(f, 3, "obs/agentview_rgb") is
the tag of one dataset.
Environment: `source ./clio_env.sh` first (clio-core bin/ on PYTHONPATH and
LD_LIBRARY_PATH, CLIO_SERVER_CONF pointing at the runtime config).
"""
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import clio_cte_core_ext as cte

_DTYPES = {"float32": np.float32, "float64": np.float64, "int8": np.int8,
           "int16": np.int16, "int32": np.int32, "int64": np.int64,
           "uint8": np.uint8, "uint16": np.uint16, "uint32": np.uint32,
           "uint64": np.uint64, "bool": np.bool_}
_client = None
PREFIX = "libero/object"
# Table I of doc/20261217_arjun_knonik_is_all.pdf: T0..T9.
TASKS = ["alphabet_soup", "cream_cheese", "salad_dressing", "bbq_sauce",
         "ketchup", "tomato_sauce", "butter", "milk", "chocolate_pudding",
         "orange_juice"]


def task_file(task):
    """File name of a task, by object ("milk") or index (7)."""
    if isinstance(task, int):
        task = TASKS[task]
    return f"pick_up_the_{task}_and_place_it_in_the_basket_demo.hdf5"


def connect():
    """Attach to the running clio-core runtime (once per process)."""
    global _client
    if _client is None:
        if not cte.clio_init(cte.RuntimeMode.kClient, False):
            raise RuntimeError("clio_init failed: is the runtime up?")
        if not cte.initialize_cte(os.environ["CLIO_SERVER_CONF"], cte.PoolQuery.Local()):
            raise RuntimeError("initialize_cte failed")
        _client = cte.get_cte_client()
    return _client


def tags(regex):
    """Tag names matching a full-string regex."""
    return connect().TagQuery(regex, 0, cte.PoolQuery.Local())


def blobs(tag_name):
    """Blob names stored under one tag. (Every cte.Tag needs connect() first.)"""
    connect()
    return list(cte.Tag(tag_name).GetContainedBlobs())


def _blob(tag, name):
    return tag.GetBlob(name, tag.GetBlobSize(name))


def _chunks(tag, threads=4):
    """The chunk_* blobs of a tag concatenated into one buffer."""
    names = [b for b in tag.GetContainedBlobs() if b.startswith("chunk_")]
    names.sort(key=lambda b: int(b[6:]))
    sizes = [tag.GetBlobSize(b) for b in names]
    offs = np.concatenate([[0], np.cumsum(sizes)]).astype(int)
    out = bytearray(int(offs[-1]))
    mv = memoryview(out)

    def get(i):
        mv[offs[i]:offs[i + 1]] = tag.GetBlob(names[i], sizes[i])

    if len(names) <= 2 or threads <= 1:
        for i in range(len(names)):
            get(i)
    else:
        with ThreadPoolExecutor(threads) as ex:
            list(ex.map(get, range(len(names))))
    return out


def manifest():
    """Manifest rows: dicts with path, size, file_id, member, tag."""
    connect()
    t = cte.Tag(PREFIX)
    rows = []
    if "manifest" not in t.GetContainedBlobs():
        return rows
    for line in _blob(t, "manifest").decode().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        path, size, file_id, member, tag = line.split("\t")
        rows.append(dict(path=path, size=int(size), file_id=int(file_id), member=member, tag=tag))
    return rows


def file_tag(filename, path=""):
    """Tag of an ingested file, or of a group or dataset inside it ("data/demo_0/actions")."""
    t = f"{PREFIX}/{filename}"
    return f"{t}/{path}" if path else t


def demo_tag(filename, demo, path=""):
    return file_tag(filename, f"data/demo_{demo}" + (f"/{path}" if path else ""))


def datasets(filename):
    """Tags of every HDF5 dataset of one ingested file."""
    base = re.escape(file_tag(filename))
    return sorted(t for t in tags(base + "/.*") if "description" in blobs(t))


def describe(tag_name):
    """The "description" blob of a dataset tag, e.g. "tensor<uint8, 148, 128, 128, 3>"."""
    connect()
    return _blob(cte.Tag(tag_name), "description").decode()


def shape(tag_name):
    """(dtype, shape) of a dataset tag, from its description."""
    m = re.fullmatch(r"tensor<(\w+)((?:, *\d+)*)>", describe(tag_name).strip())
    return m.group(1), tuple(int(x) for x in re.findall(r"\d+", m.group(2)))


def attributes(tag_name):
    """HDF5 attributes stored with a file, group or dataset tag, as a dict ({} if none)."""
    connect()
    t = cte.Tag(tag_name)
    if "attributes" not in t.GetContainedBlobs():
        return {}
    return json.loads(_blob(t, "attributes").decode() or "{}")


def read_array(tag_name):
    """A dataset ingested by the HDF5 assimilator, as a numpy array."""
    connect()
    kind, shp = shape(tag_name)
    dtype = np.dtype(kind) if re.fullmatch(r"S\d+", kind) else _DTYPES[kind]
    if 0 in shp:
        return np.zeros(shp, dtype)
    return np.frombuffer(_chunks(cte.Tag(tag_name)), dtype=dtype).reshape(shp)
