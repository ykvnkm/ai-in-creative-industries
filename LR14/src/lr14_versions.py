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
