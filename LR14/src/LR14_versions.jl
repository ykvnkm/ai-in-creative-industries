# ЛР №14, вариант 2. Проверка влияния версии torch на повтор режима A.
using Dates
W = "/user/LR12-14/LR14"
OLD = "/user/.user_venvs/py3.11/bin/python3"
NEW = "/user/lr14_torch251"
write(joinpath(W, "lr14_versions.py"), """
import hashlib, torch, torchvision
from PIL import Image
import lab14_lib as lab
content, style, a, b = lab.variant_settings(2)
c, s = lab.load(content, a["size"]), lab.load(style, a["size"])
lab.vgg()
torch.set_num_threads(3)
result, _ = lab.stylize(c, s, a)
name = "A_torch_" + torch.__version__ + ".png"
lab.save(result, name)
sha = hashlib.sha256(Image.open(name).convert("RGB").tobytes()).hexdigest()
print(torch.__version__, torchvision.__version__, sha, lab.metrics(result, c, s))
""")
println("Запуск: ", now(UTC), " UTC; Julia ", VERSION)
cd(W)
print(read(`$OLD lr14_versions.py`, String))
run(`$OLD -m venv $NEW`)
run(`$NEW/bin/python -m pip install -q torch==2.5.1+cpu torchvision==0.20.1+cpu numpy==2.1.3 Pillow==11.1.0 --extra-index-url https://download.pytorch.org/whl/cpu`)
print(read(`$NEW/bin/python lr14_versions.py`, String))
