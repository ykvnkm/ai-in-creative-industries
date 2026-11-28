# ЛР №15–16, вариант 2. Повтор A1 по паспорту в новой среде Engee.
using Dates, Downloads
W = "/user/LR1516_repeat"
PY = "/user/.user_venvs/py3.11/bin/python3"
BASE = "https://raw.githubusercontent.com/ykvnkm/ai-in-creative-industries/891f3631af7f2fe40c1e07f295c16a0d5b58addf/LR15-16/"
mkpath(W)
for path in ("src/lr1516_variant2.py", "assignment/src/lab1516_lib.py", "assignment/src/lab14_lib.py",
             "assignment/src/lab09_llm.py", "artifacts/engee/passport_run.json", "artifacts/engee/style_hokusai.jpg")
    Downloads.download(BASE * path, joinpath(W, basename(path)))
end
write(joinpath(W, "repeat.sh"), """
set -eu
cd '$W'
'$PY' -m pip install -q 'diffusers==0.32.2' 'transformers==4.57.6'
'$PY' -c 'import torchvision' || '$PY' -m pip install -q --no-deps --index-url https://download.pytorch.org/whl/cpu 'torchvision==0.19.1+cpu'
'$PY' lr1516_variant2.py repeat --passport passport_run.json --out repeat_classmate.json
""")
println("Запуск: ", now(UTC), " UTC; Julia ", VERSION)
try
    run(`sh -c "sh '$W/repeat.sh' > '$W/log.txt' 2>&1"`)
finally
    println(read(joinpath(W, "log.txt"), String))
end
