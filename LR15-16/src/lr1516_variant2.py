"""ЛР 15–16, вариант 2. Запускать из папки с библиотеками, spec.md и prompts.json."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time
from datetime import datetime, timezone
from statistics import mean

import torch
from PIL import Image

import lab1516_lib as lab
import lab14_lib as style


HERE = Path(__file__).resolve().parent
OUT = HERE / "v02"
STYLE_PAGE = "https://commons.wikimedia.org/wiki/File:Tsunami_by_hokusai_19th_century.jpg"
STYLE_DOWNLOAD = "https://upload.wikimedia.org/wikipedia/commons/a/a5/Tsunami_by_hokusai_19th_century.jpg"
MARK = "Создано с применением ИИ"
PACKAGES = ("torch", "torchvision", "diffusers", "transformers", "numpy", "Pillow")
SOURCES = ("lr1516_variant2.py", "lab1516_lib.py", "lab14_lib.py", "lab09_llm.py")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha_image(image):
    return hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()


def open_png(path):
    with Image.open(path) as image:
        return image.convert("RGB")


def save_png(image, path):
    tmp = path.with_suffix(".tmp")
    image.save(tmp, format="PNG")
    tmp.replace(path)


def prepare():
    from urllib.request import Request, urlopen
    from random import SystemRandom

    if not (HERE / "style_hokusai.jpg").is_file():
        request = Request(STYLE_DOWNLOAD, headers={"User-Agent": "RoboticsFestival-LR1516/1.0 (educational use)"})
        with urlopen(request, timeout=60) as response:
            image_path = HERE / "style_hokusai.jpg"
            temp = image_path.with_suffix(".tmp")
            temp.write_bytes(response.read())
            with Image.open(temp) as picture:
                picture.verify()
            temp.replace(image_path)

    prompts = read(HERE / "prompts.json")
    assert len(prompts) == len(lab.SEEDS)
    for prompt in prompts:
        assert all(word in prompt.lower() for word in ("mechanical arm silhouette", "deep navy and amber", "no text", "no logos", "no people"))
    config = dict(
        variant=2, client=1, spec_sha256=sha_file(HERE / "spec.md"), marking=MARK,
        generation=dict(model=lab.MODEL_ID, revision=lab.REVISION, seeds=list(lab.SEEDS),
                        size=512, steps=1, guidance=0.0, dtype="float32", threads=2,
                        prompts=prompts, origin="вариант 2, общий бриф и темы семестра"),
        transfer=dict(config=dict(style.BASE, style_layers=list(style.BASE["style_layers"])),
                      scale=style.STYLE_SCALE, image="style_hokusai.jpg", source=STYLE_PAGE,
                      license="Public Domain Mark 1.0", sha256=sha_file(HERE / "style_hokusai.jpg"),
                      weights="VGG19_Weights.IMAGENET1K_V1", threads=3),
        branches={"A": ["unsharp", "style"], "B": ["style", "unsharp"]},
        unsharp=dict(amount=1.0, sigma=1.0, threads=3),
        evaluation=dict(model=lab.CLIP_ID, revision=lab.CLIP_REV, threads=3),
        environment=dict(python=platform.python_version(), system=platform.platform(),
                         cpu=platform.processor(), machine=platform.machine(),
                         threads_available=len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count(),
                         **{name: importlib.metadata.version(name) for name in PACKAGES}),
        sources={name: sha_file(HERE / name) for name in SOURCES},
    )
    passport = OUT / "passport.json"
    if passport.exists():
        previous = read(passport)
        assert all(previous[key] == value for key, value in config.items()), "Входы прогона изменились"
        return previous
    config["started_utc"] = datetime.now(timezone.utc).isoformat()
    save(passport, config)
    save(OUT / "shuffle.json", {"seed": SystemRandom().getrandbits(64)})
    return config


def generate(pipe, p, i):
    gen = p["generation"]
    assert (gen["model"], gen["revision"], gen["steps"], gen["guidance"], gen["dtype"]) == (
        lab.MODEL_ID, lab.REVISION, 1, 0.0, "float32")
    return lab.generate(pipe, gen["prompts"][i], gen["seeds"][i], gen["size"])


def apply(raw, reference, p, mode):
    transfer = p["transfer"]
    assert transfer["scale"] == style.STYLE_SCALE
    cfg = transfer["config"]
    torch.set_num_threads(transfer["threads"])
    sharpen = p["unsharp"]
    assert sharpen["threads"] == transfer["threads"]
    x = lab.to_tensor(raw, cfg["size"])
    if p["branches"][mode][0] == "unsharp":
        x = lab.unsharp(x, sharpen["amount"], sharpen["sigma"])
        final, losses = style.stylize(x, reference, cfg)
    else:
        stylized, losses = style.stylize(x, reference, cfg)
        final = lab.unsharp(stylized, sharpen["amount"], sharpen["sigma"])
    return lab.to_pil(final), losses


def run():
    OUT.mkdir(exist_ok=True)
    p = prepare()
    gen = p["generation"]
    progress_path = OUT / "progress.json"
    progress = read(progress_path) if progress_path.exists() else {}
    if any(f"raw{i}" not in progress for i in range(1, 7)):
        pipe = lab.load_pipe(gen["threads"])
        prompt_tokens = [len(pipe.tokenizer(prompt).input_ids) for prompt in gen["prompts"]]
        assert max(prompt_tokens) <= pipe.tokenizer.model_max_length, prompt_tokens
        p["prompt_tokens"] = prompt_tokens
        save(OUT / "passport.json", p)
        for i in range(1, 7):
            name = f"raw{i}"
            if name in progress:
                continue
            t = time.perf_counter()
            image = generate(pipe, p, i - 1)
            save_png(image, OUT / f"{name}.png")
            progress[name] = dict(seconds=time.perf_counter() - t, rgb_sha256=sha_image(image))
            save(progress_path, progress)
            print(name, progress[name], flush=True)
        del pipe

    cfg = p["transfer"]["config"]
    reference = style.load(HERE / p["transfer"]["image"], cfg["size"])
    raw = [open_png(OUT / f"raw{i}.png") for i in range(1, 7)]
    assert all(sha_image(im) == progress[f"raw{i}"]["rgb_sha256"] for i, im in enumerate(raw, 1))
    finals = {}
    for mode in p["branches"]:
        finals[mode] = []
        for i, image in enumerate(raw, 1):
            name = f"{mode}{i}"
            path = OUT / f"{name}_final.png"
            if name not in progress:
                t = time.perf_counter()
                result, losses = apply(image, reference, p, mode)
                save_png(result, path)
                progress[name] = dict(seconds=time.perf_counter() - t, rgb_sha256=sha_image(result),
                                      loss_first=losses[0], loss_last=losses[-1], loss_evals=len(losses))
                save(progress_path, progress)
                print(name, progress[name], flush=True)
            result = open_png(path)
            assert sha_image(result) == progress[name]["rgb_sha256"], name
            finals[mode].append(result)

    review = OUT / "blind_sheet.png"
    order = lab.blind_sheet(finals["A"] + finals["B"], review, read(OUT / "shuffle.json")["seed"])
    names = [f"{mode}{i}" for mode in p["branches"] for i in range(1, 7)]
    save(OUT / "blind_key_private.json", {n: names[j] for n, j in order.items()})
    print("Слепой лист готов:", sha_file(review), flush=True)
    for mode, images in finals.items():
        lab.sheet(raw + images, [f"raw{i}" for i in range(1, 7)] + [f"{mode}{i}" for i in range(1, 7)],
                  OUT / f"sheet_{mode}.png")

    torch.set_num_threads(p["evaluation"]["threads"])
    client = lab.CLIENTS[p["client"]]
    images = raw + finals["A"] + finals["B"]
    vectors = torch.cat([lab.clip_embed(images=images[start:start + 3])["img"] for start in range(0, len(images), 3)])
    texts = lab.clip_embed(texts=[client["brief"], *client["themes"]])["txt"]
    scores = vectors @ texts.T * 100
    groups = {"raw": 0, "A": 6, "B": 12}
    results = {}
    for group, offset in groups.items():
        emb = vectors[offset:offset + 6]
        diversity = float((1 - emb @ emb.T)[torch.triu_indices(6, 6, offset=1).unbind()].mean())
        rows = [
            dict(theme=theme, seed=gen["seeds"][i], clip_brief=float(scores[offset + i, 0]),
                 clip_theme=float(scores[offset + i, i + 1]), edge=lab.edge(lab.to_tensor(images[offset + i])))
            for i, theme in enumerate(client["themes"])
        ]
        if group != "raw":
            for row, image, original in zip(rows, finals[group], raw):
                row.update(style.metrics(lab.to_tensor(image), lab.to_tensor(original), reference))
        results[group] = dict(rows=rows, diversity=diversity,
                              means={key: mean(row[key] for row in rows) for key in rows[0] if key not in ("theme", "seed")})
    save(OUT / "metrics.json", results)
    p.update(automatic=results, files=progress, blind_sheet_sha256=sha_file(review))
    save(OUT / "passport.json", p)
    print("Метрики записаны:", OUT / "metrics.json", flush=True)


def repeat(path, out):
    p = read(path)
    assert all(sha_file(HERE / name) == ref for name, ref in p["sources"].items())
    assert sha_file(HERE / p["transfer"]["image"]) == p["transfer"]["sha256"]
    pipe = lab.load_pipe(p["generation"]["threads"])
    raw = generate(pipe, p, 0)
    del pipe
    st = style.load(HERE / p["transfer"]["image"], p["transfer"]["config"]["size"])
    final, _ = apply(raw, st, p, "A")
    result = dict(mode="A", seed=p["generation"]["seeds"][0],
                  generated_raw=sha_image(raw), generated_final=sha_image(final),
                  expected_raw=p["files"]["raw1"]["rgb_sha256"], expected_final=p["files"]["A1"]["rgb_sha256"],
                  utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                  platform=platform.platform(), packages={name: importlib.metadata.version(name) for name in PACKAGES},
                  threads=dict(generation=p["generation"]["threads"], style=p["transfer"]["threads"]))
    result["raw_equal"] = result["generated_raw"] == result["expected_raw"]
    result["final_equal"] = result["generated_final"] == result["expected_final"]
    save_png(final, out.with_suffix(".png"))
    save(out, result)
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("run", "repeat"))
    parser.add_argument("--passport", type=Path, default=OUT / "passport.json")
    parser.add_argument("--out", type=Path, default=OUT / "repeat_A1.json")
    args = parser.parse_args()
    if args.step == "run":
        run()
    else:
        repeat(args.passport, args.out)
