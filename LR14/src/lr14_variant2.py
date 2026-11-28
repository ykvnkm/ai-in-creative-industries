"""ЛР 14, вариант 2. Входы создаются один раз, перенос повторяется явно."""
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import hashlib
import json
import platform
import time

import torch
from PIL import Image, ImageDraw

import lab14_lib as lab
from prep14 import BRIEFS, get


def rgb_sha(image):
    return hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()


root = Path.cwd()
out = root / "out14"
out.mkdir(exist_ok=True)
content, style, a, b = lab.variant_settings(2)
assert {key for key in a if a[key] != b[key]} == {"style_layers"}
revision = "b261bac6fd2cf515557d5d0707481eafa0485ec2"
model = "stabilityai/sd-turbo"
commons = "https://commons.wikimedia.org/wiki/File:Tsunami_by_hokusai_19th_century.jpg"
ref_url = "https://upload.wikimedia.org/wikipedia/commons/a/a5/Tsunami_by_hokusai_19th_century.jpg"
if not Path(style).exists():
    Path(style).write_bytes(get(ref_url))
if not Path(content).exists():
    from diffusers import AutoPipelineForText2Image

    torch.set_num_threads(2)
    pipe = AutoPipelineForText2Image.from_pretrained(model, revision=revision, torch_dtype=torch.float32)
    pipe.set_progress_bar_config(disable=True)
    gen = torch.Generator("cpu").manual_seed(101)
    pipe(prompt=BRIEFS[0], num_inference_steps=1, guidance_scale=0, height=512, width=512, generator=gen).images[0].save(content)
    del pipe

c = lab.load(content, a["size"])
s = lab.load(style, a["size"])
lab.vgg()  # Скачивание и загрузка весов за пределами замеров.
runs = {}
for tag, cfg, threads in (("A", a, 3), ("B", b, 3), ("A_repeat", a, 3), ("A_threads1", a, 1)):
    torch.set_num_threads(threads)
    start = time.perf_counter()
    result, history = lab.stylize(c, s, cfg)
    seconds = time.perf_counter() - start
    path = out / f"{tag}.png"
    lab.save(result, path)
    with Image.open(path) as image:
        checksum = rgb_sha(image)
    runs[tag] = dict(config=cfg, threads=threads, seconds=seconds, evals=len(history), sha256_rgb=checksum,
                     loss_first=history[0], loss_last=history[-1], metrics=lab.metrics(result, c, s))
    print(tag, runs[tag], flush=True)

lab.save(c, out / "content192.png")
lab.save(s, out / "style192.png")
sheet = Image.new("RGB", (4 * 192, 216), "white")
draw = ImageDraw.Draw(sheet)
for i, (label, file) in enumerate((("Content", "content192"), ("A", "A"), ("B", "B"), ("Style", "style192"))):
    draw.text((i * 192 + 5, 5), label, fill="black")
    with Image.open(out / f"{file}.png") as image:
        sheet.paste(image, (i * 192, 24))
sheet.save(out / "sheet.png")

data = dict(date_utc=datetime.now(timezone.utc).isoformat(), source=dict(content=content, style=style, commons=commons,
            reference_file=ref_url, model=model, revision=revision, seed=101, prompt=BRIEFS[0], threads=2),
            feature_weights="VGG19_Weights.IMAGENET1K_V1", style_scale=lab.STYLE_SCALE,
            python=platform.python_version(), packages={p: version(p) for p in ("torch", "torchvision", "diffusers", "transformers", "Pillow", "numpy")},
            files={name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in
                   ("journal.md", "lr14_variant2.py", "lab14_lib.py", "prep14.py", content, style)},
            runs=runs)
(out / "results_v02.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
