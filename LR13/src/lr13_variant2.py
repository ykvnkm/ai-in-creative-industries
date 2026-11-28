"""ЛР 13, вариант 2. Вызывать после run13.py prep 0."""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import numpy as np
from PIL import Image

import lab13_lib as lab

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
kind, a, b = lab.variant_settings(2)
assert {key for key in a if a[key] != b[key]} == {"model"}

rng = np.random.default_rng(2026)
test = {}
for n in (500, 2000):
    x, y = rng.standard_normal((2, n, 64))
    test[n] = lab.frechet(x, y)
assert 0 < test[2000] < test[500] and abs(lab.frechet(x, x)) < 1e-8
print("Нормальное распределение:", test, flush=True)

rows = {mode: {} for mode in "AB"}
for seed in lab.SEEDS:
    for mode, cfg in (("A", a), ("B", b)):
        row = lab.measure(kind, cfg, seed)
        rows[mode][seed] = row
        print(mode, seed, row, flush=True)
summary = [{key: [row[key] for row in rows[mode].values()] for key in lab.METRICS} for mode in "AB"]

f = lab.load_feats(kind)
real, fake = f["real_train_bilinear"], f["base_3000_bilinear"]
curve = {}
for n in (125, 250, 500, 1000, 2000):
    scores = []
    for seed in lab.SEEDS:
        rng = np.random.default_rng(seed)
        r = real[rng.choice(len(real), n, replace=False)].astype(np.float64)
        g = fake[rng.choice(len(fake), n, replace=False)].astype(np.float64)
        scores.append(lab.frechet(r, g))
    curve[n] = dict(scores=scores, mean=float(np.mean(scores)), sd=float(np.std(scores, ddof=1)))
    print(n, curve[n], flush=True)

with np.load(lab.gen_path(kind)) as images:
    for mode, cfg in (("A", a), ("B", b)):
        rng = np.random.default_rng(101)
        samples = images[cfg["model"]][rng.choice(lab.POOL, 32, replace=False)].transpose(0, 2, 3, 1)
        grid = samples.reshape(4, 8, 32, 32, 3).transpose(0, 2, 1, 3, 4).reshape(128, 256, 3)
        Image.fromarray(grid).resize((512, 256), Image.NEAREST).save(out / f"{mode}_ckpt.png")

names = ("journal.md", "lr13_variant2.py", "lab07_lib.py", "lab11_lib.py", "lab13_lib.py",
         lab.gen_path(kind), lab.feat_path(kind))
report = dict(kind=kind, config={"A": a, "B": b}, seeds=list(lab.SEEDS), test=test, per_seed=rows,
              summary=lab.G.summarize(*summary), curve=curve, date_utc=datetime.now(timezone.utc).isoformat(),
              python=platform.python_version(), packages={name: version(name) for name in (
                  "torch", "torchvision", "pytorch-fid", "numpy", "scipy")},
              threads=lab.torch.get_num_threads(), pools={name: list(ft.shape) for name, ft in f.items()},
              sha256={name: hashlib.file_digest(Path(name).open("rb"), "sha256").hexdigest() for name in names})
(out / "results_v02.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
