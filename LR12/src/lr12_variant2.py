"""ЛР 12, вариант 2. Основной расчёт или повтор в отдельной папке."""
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from PIL import Image

import lab12_lib as lab

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
kind, a, b = lab.variant_settings(2)
assert {key for key in a if a[key] != b[key]} == {"noise"}

rows = {}
for mode, cfg in (("A", a), ("B", b)):
    rows[mode] = {}
    for seed in lab.SEEDS:
        metrics, model, hist = lab.run(kind, cfg, seed)
        rows[mode][seed] = dict(metrics=metrics, hist=hist)
        if seed == 101:
            images = lab.sample(model, 32, 7).permute(0, 2, 3, 1).numpy()
            grid = images.reshape(4, 8, 32, 32, 3).transpose(0, 2, 1, 3, 4).reshape(128, 256, 3)
            Image.fromarray((grid * 255).astype(np.uint8)).resize((512, 256), Image.NEAREST).save(out / f"{mode}_s101.png")
        print(mode, seed, metrics, flush=True)

summary = [{key: [row["metrics"][key] for row in rows[mode].values()] for key in lab.METRICS} for mode in "AB"]
report = dict(kind=kind, config={"A": a, "B": b}, per_seed=rows, summary=lab.summarize(*summary),
              date_utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
              torch=torch.__version__, numpy=np.__version__, threads=torch.get_num_threads(), device=lab.DEVICE,
              sha256={name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in (
                  "journal.md", "lr12_variant2.py", "lab07_lib.py", "lab11_lib.py", "lab12_lib.py")})
(out / "results_v02.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(report["summary"], flush=True)
